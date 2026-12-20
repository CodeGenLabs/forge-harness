"""Run a real Forge lifecycle in a throwaway Git repository, outside pytest."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from typing import TextIO


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def run(repo: Path, log: TextIO, *args: str, expected: int = 0, contains: str = "") -> str:
    # Render the matrix interpreter consistently without exposing user paths.
    display = ("python", *args[1:]) if args[0] == sys.executable else args
    print("$", subprocess.list2cmdline(display), file=log, flush=True)
    # Never inherit a parent checkout or index from an invoking Git hook.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
    env["PYTHONUTF8"] = "1"
    result = subprocess.run(args, cwd=repo, env=env, capture_output=True, text=True, timeout=90,
                            encoding="utf-8", errors="replace")
    output = result.stdout + result.stderr
    print(output.rstrip(), f"exit {result.returncode}", sep="\n", file=log, flush=True)
    require(result.returncode == expected and contains in output,
            f"{args!r}: expected exit {expected} containing {contains!r}, "
            f"got {result.returncode}: {output[-900:]}")
    return result.stdout


def exercise(repo: Path, log: TextIO) -> None:
    def git(*args: str) -> str:
        return run(repo, log, "git", *args).strip()

    def forge(*args: str, expected: int = 0, contains: str = "") -> str:
        return run(repo, log, sys.executable, "-m", "forge", *args,
                   expected=expected, contains=contains)

    def write(name: str, text: str) -> None:
        path = repo / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def commit(message: str) -> None:
        git("add", "-A")
        git("commit", "-qm", message)

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Forge CI")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "core.autocrlf", "false")
    forge("init", "--no-skills")
    write(".gitignore", "__pycache__/\n.fixture-ran\n")
    write(".forge/config.yaml", """version: 1
commands:
  build: none
  lint: none
  typecheck: none
  ui: none
  test: '{python} -m unittest discover -s tests -v'
  test_fast: '{python} -m unittest discover -s tests -v'
""")
    commit("initialize fixture")
    git("branch", "change/0001-collision")
    forge("change", "new", "collision", "--branch", expected=2, contains="already exists")
    require(git("branch", "--show-current") == "main" and not git("status", "--porcelain"),
            "failed branch creation mutated the checkout")
    forge("change", "new", "greeting", "--track", "B", "--branch")
    name = "0002-greeting"
    require(git("branch", "--show-current") == f"change/{name}", "wrong checkout")
    root = f"changes/{name}"
    change = ("--change", "2")
    preview = ("archive", *change, "--dry-run")
    write(f"{root}/proposal.md", "# Greeting\n\nPrint a greeting.\n\n## Claims touched\nNone.\n")
    write(f"{root}/spec/greeting/spec.md", """## Purpose

The example command greets a visitor by name so a caller can confirm the program accepted its input.

## ADDED Requirements

### Requirement: REQ-greet-user - Greeting
The program SHALL greet a named visitor.

#### Scenario: Greet Ada
- Given a visitor named Ada
- When the program runs
- Then it prints Hello Ada
""")
    write(f"{root}/tasks.md", "- [x] Greet the visitor (REQ-greet-user)\n")
    write("greeting.py", """def greet(name):
    return 'Hello ' + name

if __name__ == '__main__':
    print(greet('Ada'))
""")
    write("tests/test_greeting.py", """import unittest
from pathlib import Path
from greeting import greet

class Greeting(unittest.TestCase):
    # @covers REQ-greet-user
    def test_ada(self):
        self.assertEqual(greet('Ada'), 'Hello Ada')
        Path('.fixture-ran').touch()
""")
    commit("implement greeting")
    forge("doctor")
    forge("gate", "spec:post", *change)
    run(repo, log, sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v",
        contains="test_ada")
    forge("sync", "derived")
    commit("sync fixture")

    def verify_fixture(flag: str, expected: int = 0) -> dict:
        marker = repo / ".fixture-ran"
        marker.unlink(missing_ok=True)
        output = forge("verify", *change, flag, "--json", expected=expected)
        require(marker.is_file(), f"{flag} did not execute the fixture test")
        print("observed fixture test marker", file=log)
        try:
            return json.loads(output)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"invalid verification JSON: {output[-500:]}") from exc

    fast = verify_fixture("--fast")
    require(fast["mode"] == "fast" and fast["gates"]["tests"]["status"] == "pass",
            "fast verification did not execute tests")
    forge(*preview, expected=1, contains="verification report was produced with --fast")

    forge("evidence", "plan", *change)
    forge("evidence", "init", *change, "--mode", "full")
    stdout = run(repo, log, sys.executable, "greeting.py").strip()
    require(stdout == "Hello Ada", "incorrect greeting")
    walk = f"{root}/evidence/walkthrough.md"
    template = (repo / walk).read_text(encoding="utf-8")
    require(template.count("[PASTE REAL COMMAND AND OUTPUT]") == 1, "unexpected evidence template")
    write(walk, template.replace("<!-- forge:template -->\n", "")
          .replace("[PASTE REAL COMMAND AND OUTPUT]", f"$ python greeting.py\n  {stdout}")
          .replace("[PENDING]", "PASS").replace("[PASS / FAIL]", "PASS"))
    forge("evidence", "check", *change)
    commit("record evidence")
    full = verify_fixture("--sync")
    require(full["mode"] == "full" and full["verdict"] == "pass"
            and full["gates"]["tests"]["status"] == "pass"
            and full["gates"]["functional_evidence"]["status"] == "pass"
            and full["advisory_pending"] == ["debt", "no_new_skips"],
            "full report lacks measured evidence or advisory pending checks")
    commit("publish full report")
    forge("gate", "verify:post", *change)
    forge(*preview, contains="would move")
    require(not git("status", "--porcelain") and (repo / root).is_dir(),
            "archive preview mutated fixture")
    write("greeting.py", (repo / "greeting.py").read_text(encoding="utf-8")
          + "\ndef other(): return 1\n")
    commit("change code without reverification")
    forge("gate", "verify:post", *change, expected=1, contains="stale verification report")
    forge(*preview, expected=1, contains="stale verification report")
    with (repo / ".forge/config.yaml").open("a", encoding="utf-8") as cfg:
        cfg.write("verification:\n  required_pending: [no_new_skips]\n")
    commit("require proof")
    strict = verify_fixture("--sync", expected=1)
    require(strict["verdict"] == "unproven" and strict["blocking_pending"] == ["no_new_skips"],
            "required pending check did not block verification")
    forge(*preview, expected=1, contains="required but unchecked: no_new_skips")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    args.log.parent.mkdir(parents=True, exist_ok=True)
    with args.log.open("w", encoding="utf-8") as log:
        print(platform.system(), platform.python_version(), file=log)
        try:
            with tempfile.TemporaryDirectory(prefix="forge lifecycle ") as folder:
                exercise(Path(folder), log)
        except Exception as exc:
            print(f"FAIL: {exc}", file=log)
            raise
        print("PASS: lifecycle", file=log)
    print(f"Lifecycle passed. Log: {args.log}")


if __name__ == "__main__":
    main()
