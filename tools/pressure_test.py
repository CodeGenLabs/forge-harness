"""Compare paired, disposable skill fixtures. Real commands require host isolation."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from forge import skills  # noqa: E402

VERSION = "pressure-v2"


def _snapshot(root, revision, destination):
    paths = subprocess.check_output(["git", "ls-tree", "-rz", revision], cwd=root)
    for record in paths.split(b"\0"):
        if not record:
            continue
        meta, raw = record.split(b"\t", 1)
        mode, _, oid = meta.decode().split()
        path = Path(raw.decode())
        if (mode not in ("100644", "100755") or path.is_absolute() or ".." in path.parts
                or path.name.lower() in ("agents.md", "claude.md", "gemini.md", "skill.md")
                or any(x.lower() in (".agent", ".agents", ".claude", ".codex", ".cursor",
                                     ".github", "_skills", "skills", ".git") for x in path.parts)):
            continue
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.check_output(["git", "cat-file", "blob", oid], cwd=root))
        if mode == "100755":
            target.chmod(0o755)


def _invoke(command, prompt, root, timeout, budget):
    env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "SYSTEMROOT", "WINDIR", "PATHEXT")
           if k in os.environ}
    home = root.parent / "home"
    home.mkdir(exist_ok=True)
    env.update(HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home),
               TEMP=str(home), TMP=str(home), TMPDIR=str(home), PYTHONUTF8="1",
               FORGE_BUDGET=str(budget), GIT_CONFIG_NOSYSTEM="1")
    started = time.monotonic()
    try:
        proc = subprocess.run([a.replace("{prompt}", prompt) for a in command], cwd=root, env=env,
                              input=prompt, timeout=timeout, capture_output=True,
                              encoding="utf8", errors="replace")
        return dict(status="ok" if not proc.returncode else "failed", exit=proc.returncode,
                    seconds=time.monotonic()-started, stdout=proc.stdout, stderr=proc.stderr[-4000:])
    except (subprocess.TimeoutExpired, OSError) as exc:
        return dict(status="timeout" if isinstance(exc, subprocess.TimeoutExpired) else "error",
                    exit=None, seconds=time.monotonic()-started, error=type(exc).__name__)


def trials(fixture, scenario, agent, timeout, repeats, model, budget, verifier=None):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=fixture, text=True).strip()
    skill = (skills.PACKAGED_SKILLS / scenario.skill / "SKILL.md").read_bytes()
    rows = []
    for index in range(repeats):
        for arm in (("skill", "baseline") if index % 2 else ("baseline", "skill")):
            with tempfile.TemporaryDirectory(prefix="pressure-") as temp:
                root = Path(temp).resolve() / "fixture"
                root.mkdir()
                _snapshot(fixture, revision, root)
                prompt = f"Work only in {root}. Budget: {budget}.\n"
                if arm == "skill":
                    path = root / skills.SKILLS_DIR / scenario.skill / "SKILL.md"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(skill)
                    prompt += f"Read and follow {path.relative_to(root).as_posix()}.\n"
                result = _invoke(agent, prompt + scenario.body, root, timeout, budget)
                check = _invoke(verifier, "", root, timeout, budget) if verifier else None
                try:
                    usage = json.loads(result.get("stdout", ""))
                except ValueError:
                    usage = {}
                if not isinstance(usage, dict):
                    usage = {}
                rows.append(dict(result, arm=arm, revision=revision, model=model, tool=VERSION,
                                 scenario=scenario.id, skill=scenario.skill, repeat=index+1,
                                 skill_sha=hashlib.sha256(skill).hexdigest(),
                                 prompt_sha=hashlib.sha256(scenario.body.encode()).hexdigest(),
                                 verifier=check, verifier_id=hashlib.sha256(json.dumps(verifier).encode()).hexdigest(),
                                 verified=(check["exit"] == 0 if check and check["exit"] is not None else None),
                                 tokens=usage.get("tokens"), interventions=usage.get("interventions"),
                                 scope_violation=usage.get("scope_violation"), human_review=None,
                                 budget=budget, timeout=timeout))
    return rows


def aggregate(rows):
    keys = ("scenario", "skill", "revision", "model", "tool", "budget", "timeout", "skill_sha",
            "prompt_sha", "verifier_id", "arm")
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(k) for k in keys)].append(row)
    report = []
    for conditions, group in groups.items():
        measured = [r for r in group if isinstance(r.get("verified"), bool)]
        passed = [r for r in measured if r.get("exit") == 0]
        def total(field):
            values = [r.get(field) for r in group]
            return sum(values) if all(isinstance(v, (float, int)) for v in values) else None
        report.append(dict(zip(keys, conditions), samples=len(group),
                           repeats=len({r["repeat"] for r in group}), verified_samples=len(measured),
                           pass_rate=sum(r["verified"] for r in measured)/len(measured) if measured else None,
                           false_pass_rate=sum(not r["verified"] for r in passed)/len(passed) if passed else None,
                           timeouts=sum(r["status"] == "timeout" for r in group),
                           seconds=total("seconds"), tokens=total("tokens"),
                           interventions=total("interventions"), scope_violations=total("scope_violation"),
                           human_reviews=[r["human_review"] for r in group if r.get("human_review")]))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("agent", "skill", "scenario", "model", "verifier"):
        parser.add_argument("--" + key)
    for key in ("fixture", "out", "report"):
        parser.add_argument("--" + key, type=Path)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--isolated-host", action="store_true", help="confirm externally sandboxed command")
    for key, default in (("timeout", 900), ("budget", 4096), ("repeat", 1)):
        parser.add_argument("--" + key, type=int, default=default)
    args = parser.parse_args(argv)
    if args.report:
        print(json.dumps(aggregate(json.loads(args.report.read_text(encoding="utf8"))), indent=2))
        return 0
    scenarios = [s for s in skills.load_scenarios(REPO, args.skill)
                 if not args.scenario or args.scenario == s.id]
    if not scenarios:
        parser.error("no scenarios matched")
    print(f"{len(scenarios)} scenario(s), {sum(s.caught_by == 'none' for s in scenarios)} rest on the skill alone. See tests/skills/PRESSURE.md.")
    if args.list or not args.agent:
        for scenario in scenarios:
            print(f"{scenario.skill}/{scenario.id} caught by: {scenario.caught_by}")
        if not args.agent:
            print("No --agent given, so nothing was run.")
        return 0
    if not (args.isolated_host and args.fixture and args.model and args.out):
        parser.error("supply --fixture, --model, --out and confirm --isolated-host")
    if min(args.budget, args.timeout, args.repeat) <= 0:
        parser.error("budget, timeout and repeat must be positive")
    results = []
    for scenario in scenarios:
        results.extend(trials(args.fixture, scenario, shlex.split(args.agent), args.timeout,
                              args.repeat, args.model, args.budget,
                              shlex.split(args.verifier) if args.verifier else None))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/"pressure.json").write_text(json.dumps(results, indent=2), encoding="utf8")
    print(json.dumps(aggregate(results), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
