"""`forge verify`: evidence that a change is done, as an artifact.

Not an opinion. `verification.json` is generated and never authored, because
an authored verification report is a place to write "all tests pass" without
having run them - which is the exact failure Superpowers wrote a whole skill
to prevent.

**Tests passing is item 1 of 8** (WORKFLOW.md section 3.9). That is the
concrete answer to "the harness must not declare success merely because tests
pass":

1. build, typecheck, lint, test - fresh output, captured here, not remembered
2. every `REQ-*` in this change discharged by a test carrying its `@covers` tag
3. every `enforced` claim in the touch set still proved by its evidence
4. `impact.md`'s claim-touch account complete
5. no open unwaived drift touching this change's claims
6. no open unwaived debt introduced by this change
7. `derived/` regenerates to a no-op
8. no test skipped that was passing before this change

Debt and skips use an optional ledger and approved skip baseline.
Unconfigured projects retain their pending-check policy.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import stat
import re
import shutil as _shutil
import subprocess
import time
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from . import derive, gitio, impact, measure, spec, validate
from .change import Change
from .config import PENDING_CHECKS, Config, load_config, python_argv

__all__ = ["VERIFICATION_FILE", "verify", "read_verification", "CONDITIONS",
           "resolve_command", "DEFAULT_TIMEOUT"]

#: Seconds a single `commands.*` line may run before the condition is
#: recorded `unavailable`. Overridable per project (`commands.timeout`)
#: and per run (`--timeout`): this repository's own suite exceeds the
#: old hardcoded 900, so `tests` could never pass on it.
DEFAULT_TIMEOUT = 900

VERIFICATION_FILE = "verification.json"
REPORT_VERSION = 1

#: Which conditions may be waived, from WORKFLOW.md section 3.9. Conditions
#: 1-4 and 7 are not waivable: they are the ones that say whether the change
#: does what it said, and a waiver on those is a change that was never
#: verified at all.
WAIVABLE = ("drift", "debt")

CONDITIONS = (
    "build", "typecheck", "lint", "tests", "ui",
    "requirement_cover", "claim_evidence", "claim_touch",
    "functional_evidence",
    "drift", "debt", "derived_fresh", "no_new_skips", "input_freshness",
)


@dataclass
class Command:
    name: str
    line: str


def _commands(repo: Path) -> dict[str, str]:
    """`commands:` from `.forge/config.yaml`.

    A project that declares none gets `unavailable`, not `pass`. The harness
    cannot know how to build a repository it was never told about, and
    guessing (`npm test` because a package.json exists) is how a verification
    report ends up green for a suite that never ran.
    """
    import yaml

    target = repo / ".forge/config.yaml"
    if not target.is_file():
        return {}
    try:
        raw = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    section = raw["commands"] if isinstance(raw, dict) and isinstance(raw.get("commands"), dict) else {}
    return {str(k): str(v) for k, v in section.items() if v}


#: Keys under `commands:` that configure the runner rather than name a command.
#: `forge doctor` would otherwise try to resolve `1800` as a program.
_NOT_A_COMMAND = frozenset({"timeout"})


#: What a project writes to say a step does not exist here, as opposed to
#: saying nothing, which means it has not got round to declaring one.
_NONE_SPELLINGS = frozenset({"none", "n/a", "not applicable", "-"})


def _is_none(line: str | None) -> bool:
    return bool(line) and line.strip().lower() in _NONE_SPELLINGS


def commands(repo: Path) -> dict[str, str]:
    """The declared commands, without the runner's own settings.

    A step declared `none` is not a command and is not offered to `forge
    doctor` for resolution - asking whether `none` is on PATH would report the
    honest answer as a problem.
    """
    return {k: v for k, v in _commands(repo).items()
            if k not in _NOT_A_COMMAND and not _is_none(v)}


def resolve_command(repo: Path, line: str) -> str | None:
    """Use the same preflight for doctor and execution."""
    return _prepare_command(repo, line)[1]


def _prepare_command(repo: Path, line: str) -> tuple[str | list[str], str | None]:
    try:
        args = python_argv(repo, line)
    except ValueError as exc:
        return line, f"invalid Python command: {exc}"
    if args is not None:
        return args, None
    return line, _shell_problem(repo, line)


def _shell_problem(repo: Path, line: str) -> str | None:
    """Why *line* cannot be run, or None if it can.

    `forge bootstrap seal` detects `pytest` from a manifest, and a bare console
    script is only on PATH while the project's virtualenv is activated. Run
    through the shell without it, the command does not exist and the condition
    reports `fail` - a verification that says the suite failed when the suite
    was never started, which is the one thing this report must never do.

    Only the first token is resolved, and only when it looks like a program
    rather than a path or a shell construct. Anything containing a separator,
    a quote or an operator is handed to the shell untouched: the shell is
    better at shell than this function is.
    """
    head = line.strip().split()[:1]
    if not head:
        return "the command is empty"
    token = head[0]
    # `=` is here for the `FOO=1 cmd` prefix: an env-var assignment is a shell
    # construct whose first token is not a program at all, and resolving it
    # would report the assignment itself as a missing binary.
    if any(ch in token for ch in "/\\\"'$%(){}<>|&;="):
        return None
    if _shutil.which(token):
        return None
    for relative in (f".venv/Scripts/{token}.exe", f".venv/bin/{token}",
                     f"venv/Scripts/{token}.exe", f"venv/bin/{token}"):
        if (repo / relative).is_file():
            return (f"{token!r} is not on PATH, but {relative} exists - write "
                    f"that path in the command, spelled for this platform's shell")
    return f"{token!r} is not on PATH"


def _run(repo: Path, name: str, line: str, timeout: int) -> dict:
    command, unresolvable = _prepare_command(repo, line)
    if unresolvable:
        # `unavailable`, not `fail`. The project declared a command this
        # machine cannot run; that is a fact about the setup, and calling it a
        # failing build is how a report gets disbelieved and then ignored.
        return {**_unavailable(
            unresolvable,
            "correct `commands` in .forge/config.yaml, or activate the "
            "environment the command needs",
        ), "cmd": line}
    t0 = time.perf_counter()
    observed = {}
    try:
        if name == "tests" and (repo / measure.BASELINE).is_file():
            with tempfile.TemporaryDirectory(prefix="forge-junit-") as temp:
                target = Path(temp) / "tests.xml"
                completed = subprocess.run(
                    command, cwd=repo, shell=isinstance(command, str), capture_output=True,
                    timeout=timeout, env={**os.environ, "FORGE_JUNIT_XML": str(target)})
                try:
                    observed["junit"] = measure.junit(target)
                except (OSError, ValueError, ET.ParseError) as exc:
                    observed["junit_error"] = type(exc).__name__
        else:
            completed = subprocess.run(
                command, cwd=repo, shell=isinstance(command, str), capture_output=True, timeout=timeout,
            )
    except subprocess.TimeoutExpired:
        # Also `unavailable`: a command that ran out of time did not fail, and
        # recording "we do not know" as "it failed" throws away the one
        # distinction the rest of this module is careful to keep.
        return {**_unavailable(
            f"timed out after {timeout}s",
            "raise `commands.timeout` in .forge/config.yaml, pass --timeout, "
            "or make the command faster",
        ), "cmd": line}
    except OSError as exc:
        return {"status": "fail", "cmd": line, "error": str(exc)}
    duration_ms = max(0, int(round((time.perf_counter() - t0) * 1000)))
    out = {
        "status": "pass" if completed.returncode == 0 else "fail",
        "cmd": line,
        "exit": completed.returncode,
        "duration_ms": duration_ms,
        **observed,
    }
    if completed.returncode != 0:
        out.update(_failure_lines(completed))
    return out


#: Lines that name what failed, rather than lines that happen to be last.
#: Measured on a monorepo: `tests` failed and the recorded tail was five lines
#: of an indented code fragment with no test name and no file in it, so the
#: only way to learn what broke was to re-run the suite by hand.
_INTERESTING_RE = re.compile(
    r"(?i)\b(fail(ed|ure|s)?|error|assert\w*|expected|not ok|panic|"
    r"traceback|exception)\b|[✕×✗]|^\s*(FAIL|ERR)")

#: A runner's progress chatter, which matches nothing useful and drowns what
#: does. Vitest prints one line per *passing* file with a tick and a duration;
#: keying on `.test.` pulled every one of them into a list headed "failures".
_NOISE_RE = re.compile(r"\(\d+ tests?\)\s*\d+m?s\s*$|^\s*[✓√?]\s|^\s*\d+\s*passed")

#: Terminal colour, which a JSON report does not render and a reader does not
#: want. Stripped rather than kept: `\x1b[31m` around every useful word makes
#: the file unreadable in exactly the situation it is read.
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def _failure_lines(completed: subprocess.CompletedProcess) -> dict:
    """What a person deciding whether to sync needs, and no build log.

    Both streams: a test runner usually reports to stdout and a compiler to
    stderr, and recording only one of them is how a report says a command
    failed and declines to say how.
    """
    text = "\n".join(
        _ANSI_RE.sub("", stream.decode("utf-8", "replace"))
        for stream in (completed.stdout, completed.stderr) if stream
    )
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return {}
    named = [ln for ln in lines
             if _INTERESTING_RE.search(ln) and not _NOISE_RE.search(ln)]
    return {
        # The lines that say what broke, capped so the report stays readable.
        "failures": named[:12] if named else [],
        # Kept as well, because a command can fail with nothing recognisable in
        # its output and an empty `failures` would then read as "no reason".
        "tail": lines[-5:],
    }


def _unavailable(reason: str, fix: str) -> dict:
    """A condition this *project* has not made checkable. Blocks the verdict."""
    return {"status": "unavailable", "reason": reason, "fix": fix}


def _pending(reason: str, fix: str) -> dict:
    """A check deferred to a full, configured run."""
    return {"status": "pending", "reason": reason, "fix": fix}


def _deltas(repo: Path, item: Change) -> list[spec.Delta]:
    return [
        spec.parse_delta((repo / path).read_text(encoding="utf-8", errors="replace"),
                         path, spec.capability_of(path, item.relative))
        for path in spec.delta_files(repo, item.relative)
    ]


def _input_snapshot(repo: Path, item: Change) -> dict[str, str]:
    """Hash Git identities separately from actual bytes used by commands.

    Publishing a report never counts as an edit. Derived files count by
    working content only, since --amend stages them after verification.
    """
    report = f"{item.relative}/{VERIFICATION_FILE}"
    # Forge reads these even when a project keeps its local policy out of Git.
    paths = {".forge/config.yaml", f".forge/schema/{item.workflow}.yaml", measure.BASELINE, measure.LEDGER}
    paths.update(p.relative_to(repo).as_posix() for p in (repo / measure.RULES).rglob("*")
                 if p.suffix in (".yaml", ".yml"))
    snapshot = {}
    for layer, args in (
        ("head", ("ls-tree", "-rz", "HEAD")),
        ("index", ("ls-files", "--stage", "-z")),
    ):
        digest = hashlib.sha256()
        for entry in gitio.git(repo, *args).split("\0"):
            if not entry:
                continue
            _, name = entry.split("\t", 1)
            if name == report:
                continue
            paths.add(name)
            if not name.startswith(derive.DERIVED_DIR + "/"):
                digest.update(entry.encode("utf-8") + b"\0")
        snapshot[layer] = digest.hexdigest()

    others = gitio.git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    paths.update(name for name in others.split("\0") if name and name != report)
    ignored = gitio.git(repo, "ls-files", "--others", "--ignored", "--exclude-standard",
                        "-z", "--", item.relative, "docs/system", ".forge/schema")
    paths.update(name for name in ignored.split("\0") if name and name != report)
    digest = hashlib.sha256()
    for name in sorted(paths):
        path = repo / name
        digest.update(name.encode("utf-8") + b"\0")
        try:
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            digest.update(b"missing\0")
            continue
        digest.update(str(mode).encode() + b"\0")
        if stat.S_ISLNK(mode):
            digest.update(os.fsencode(path.readlink()) + b"\0")
        elif stat.S_ISREG(mode):
            content = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    content.update(block)
            digest.update(content.digest())
        elif stat.S_ISDIR(mode):
            # A gitlink is represented by its commit in the index. Also
            # distinguish a submodule checked out at another commit.
            if (path / ".git").exists():
                digest.update(gitio.rev_parse(path, "HEAD").encode() + b"\0")
        else:
            raise OSError(f"unsupported verification input: {name}")
    snapshot["workspace"] = digest.hexdigest()
    return snapshot


def _sample(repo: Path, item: Change) -> tuple[dict[str, str], str]:
    try:
        return _input_snapshot(repo, item), ""
    except (OSError, gitio.GitError) as exc:
        return {}, f"could not inspect verification inputs: {exc}"


def pending_policy(cfg: Config, gates: dict, waived: tuple[str, ...] = ()) -> dict:
    """Compute policy from observed statuses, never from a stored verdict."""
    pending = {k for k, g in gates.items() if g.get("status") == "pending"}
    required = set(cfg.required_pending)
    conflict = required.intersection(waived)
    error = cfg.pending_policy_error or cfg.error
    if conflict:
        error = "cannot waive required checks: " + ", ".join(sorted(conflict))
    return {
        "blocking_pending": sorted(pending & required),
        "advisory_pending": sorted(pending - required),
        "policy_error": error,
    }


def report_problem(repo: Path, item: Change, report: dict) -> str:
    """Return the reason this full pass cannot be reused, or an empty string."""
    if report.get("mode") == "fast":
        return "verification report was produced with --fast; run full verification"
    commit = report.get("commit")
    if (type(report.get("format_version")) is not int or report["format_version"] != REPORT_VERSION
            or report.get("mode") != "full" or report.get("change") != item.name
            or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", commit)
            or "base" not in report or not isinstance(report.get("inputs"), dict)):
        return "incomplete, incompatible or wrong-change verification report"
    gates = report.get("gates")
    if not isinstance(gates, dict) or set(gates) != set(CONDITIONS):
        return "incomplete verification conditions"
    summaries = {"waived": [], "pending": [], "skipped": [], "failing": [], "unproven": []}
    for key, gate in gates.items():
        status = gate.get("status") if isinstance(gate, dict) else None
        if status == "pass":
            if key == "debt" and gate != measure.debt(repo, impact.resolve_base(repo, item)):
                return "unsupported pass for unmeasured condition: debt"
            if key == "no_new_skips":
                tests = gates.get("tests")
                if (not isinstance(tests, dict) or tests.get("status") != "pass"
                        or gate != measure.skips(repo, tests.get("junit"), impact.resolve_base(repo, item))):
                    return "unsupported pass for unmeasured condition: no_new_skips"
            continue
        if ((status == "waived" and key in WAIVABLE)
                or (status == "pending" and key in PENDING_CHECKS)
                or (status == "skipped" and key in ("build", "typecheck", "lint", "tests", "ui"))):
            summaries[status].append(key)
        else:
            return f"inconsistent verification condition: {key}"
    if any(report.get(key) != sorted(names) for key, names in summaries.items()):
        return "incomplete or inconsistent verification summaries"
    current, error = _sample(repo, item)
    if error:
        return error
    if report["inputs"] != current:
        changed = [k for k in current if report["inputs"].get(k) != current[k]]
        return "stale verification report; changed inputs: " + ", ".join(changed)
    cfg = load_config(repo)
    policy = pending_policy(cfg, gates, tuple(summaries["waived"]))
    if policy["policy_error"]:
        return policy["policy_error"]
    if policy["blocking_pending"]:
        return "required but unchecked: " + ", ".join(policy["blocking_pending"])
    # F03 passes without these additive fields remain valid under the default.
    if cfg.required_pending or policy.keys() & report.keys():
        if any(key not in report or report[key] != value for key, value in policy.items()):
            return "inconsistent pending verification policy"
    return ""


def verify(repo: Path, item: Change, *, waived: tuple[str, ...] = (),
           timeout: int | None = None, run_commands: bool = True,
           fast: bool = False) -> dict:
    """Produce the verification report. Writes nothing; the caller decides."""
    from .validate import Issue

    inputs, sample_error = ({}, "") if fast else _sample(repo, item)
    gates: dict[str, dict] = {}
    cfg = load_config(repo)
    commands = _commands(repo)
    if timeout is None:
        # `commands.timeout` sits beside the commands it bounds, because
        # how long a suite takes is a property of the project, not of the
        # kernel that starts it.
        try:
            timeout = max(1, int(commands.get('timeout', DEFAULT_TIMEOUT)))
        except (TypeError, ValueError):
            timeout = DEFAULT_TIMEOUT

    # 1. build / typecheck / lint / tests / ui
    #
    # `ui` exists because type-checking, linting and the build all pass while
    # the layout breaks - a separate class of defect that needs its own check.
    # The kernel renders nothing and gains no dependency: it runs the line the
    # project declared, which is expected to be that project's own Playwright
    # and axe suite. Evidence, not opinion, exactly as for `tests`.
    runnable: list[tuple[str, str]] = []
    for name in ("build", "typecheck", "lint", "tests", "ui"):
        key = "test" if name == "tests" else name
        if fast and name == "ui":
            gates[name] = {
                "status": "skipped",
                "reason": "skipped in --fast mode; run full forge verify before merging",
            }
            continue
        if fast and name == "tests":
            line = commands.get("test_fast") or commands.get("test")
        else:
            line = commands.get(key)
        if _is_none(line):
            # "This project has no such step" and "this project has not told us
            # its command" are different answers, and only the second is a debt.
            # Without the distinction a library with no build step can never
            # reach a passing verdict, so it either writes a fake command or
            # stops looking at the verdict - and a fake command is the worse
            # outcome, because it reports green for a step nobody ran.
            gates[name] = {
                "status": "skipped",
                "reason": f"`commands.{key}: none` - this project has no {name} step",
            }
        elif not line:
            gates[name] = _unavailable(
                f"no `commands.{key}` in .forge/config.yaml",
                f"declare it, write `{key}: none` if this project genuinely has no "
                f"{name} step, or accept that this condition is unproven - guessing "
                f"the command is how a report goes green for a suite that never ran",
            )
        elif not run_commands:
            gates[name] = _unavailable("commands were not run (--no-run)",
                                       "re-run without --no-run before syncing")
        else:
            runnable.append((name, line))

    # forge:PIT-build-before-parallel-verify
    if runnable and runnable[0][0] == "build":
        _, build_line = runnable.pop(0)
        gates["build"] = _run(repo, "build", build_line, timeout)

    if runnable:
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(runnable)) as pool:
            futures = {
                name: pool.submit(_run, repo, name, line, timeout)
                for name, line in runnable
            }
            for name, fut in futures.items():
                gates[name] = fut.result()

    deltas = _deltas(repo, item)
    promised = spec.promised_requirements(deltas)
    covers = (((derive.read_json(repo / derive.DERIVED_DIR / "tests.json") or {})
               .get("data") or {}).get("covers_index") or {})

    # 2. requirement coverage
    undischarged = sorted(i for i in promised if not covers.get(i))
    from . import quality
    incomplete = quality.blockers(item)
    gates["requirement_cover"] = {
        "status": "fail" if undischarged or incomplete else "pass",
        **({"quality_blockers": incomplete} if incomplete else {}),
        "requirements": len(promised),
        "discharged": len(promised) - len(undischarged),
        "undischarged": undischarged,
    }

    # 3. enforced claims in the touch set still proved by their evidence
    computed = impact.compute_impact(repo, item)
    store_issues = validate.check_store(repo)
    failing = sorted({i.claim for i in store_issues
                      if i.code == "store.evidence_required" and i.claim
                      and i.claim in computed.touched})
    enforced = [c for c in computed.touched.values()
                if c.claim and c.claim.status == "enforced"]
    gates["claim_evidence"] = {
        "status": "fail" if failing else "pass",
        "enforced_claims": len(enforced),
        "failing": failing,
    }

    # 4. the claim-touch account. The unaccounted set is recomputed here
    # rather than scraped out of the issue list: the "there is no impact.md at
    # all" issue names the claims in its message and carries no single claim
    # id, so reading the issues would report zero unaccounted claims in the
    # one case where every claim is unaccounted.
    touch_issues = [i for i in impact.check_claim_touch(repo, item, computed, Issue)
                    if i.level == "ERROR"]
    account_file = impact.account_path(repo, item)
    accounted = set(impact.parse_account(
        account_file.read_text(encoding="utf-8", errors="replace")
    ).by_id) if account_file.is_file() else set()
    gates["claim_touch"] = {
        "status": "fail" if touch_issues else "pass",
        "unaccounted": sorted(set(computed.touched) - accounted),
    }

    # 4b. functional walkthrough evidence (or reasoned skip_evidence)
    if fast:
        gates["functional_evidence"] = {
            "status": "skipped",
            "reason": "deferred in --fast mode; run capture-evidence before full merge-gate verify",
        }
    else:
        from . import walkthrough as _walkthrough

        ev_issues = [i for i in _walkthrough.check_evidence(repo, item) if i.level == "ERROR"]
        skipped_reason = item.skipped(_walkthrough.SKIP_KEY)
        if ev_issues:
            gates["functional_evidence"] = {
                "status": "fail",
                "issues": [f"{i.code}: {i.message}" for i in ev_issues],
                "reason": ev_issues[0].message,
            }
        elif skipped_reason:
            gates["functional_evidence"] = {
                "status": "pass",
                "mode": "skip",
                "reason": f"skipped with reason: {skipped_reason}",
            }
        else:
            gates["functional_evidence"] = {
                "status": "pass",
                "mode": "captured",
            }

    # 5. drift, from the ledger
    #
    # Scoped to the claims this change is accountable for, not to the whole
    # store. A change is not responsible for drift somebody else left open in
    # a corner of the repository it never touched, and making it so is how a
    # condition becomes one people waive by reflex.
    from . import ledger as _ledger

    accountable = set(computed.touched)
    still_open = [e for e in _ledger.open_entries(repo)
                  if not accountable or e.claim in accountable]
    gates["drift"] = {
        "status": "fail" if still_open else "pass",
        "open": [e.id for e in still_open],
        "claims": sorted({e.claim for e in still_open if e.claim}),
        "reason": ("every claim this change touches is either fresh or has a "
                   "recorded verdict" if not still_open else
                   "a claim this change touches has drift nobody has ruled on"),
    }

    rule_errors = measure.conformance(repo, item)
    if rule_errors:
        gates["drift"].update(status="fail", reason="claim rule violations",
                              violations=[err.to_dict() for err in rule_errors])
    gates["debt"] = measure.debt(repo, computed.base)
    if fast:
        gates["no_new_skips"] = _pending("partial test selection", "run full verification")
    else:
        gates["no_new_skips"] = measure.skips(repo, gates["tests"].get("junit"), computed.base)

    # 7. derived tier
    if fast:
        gates["derived_fresh"] = {
            "status": "skipped",
            "reason": "deferred in --fast mode; run forge sync derived and full forge verify before merging",
        }
    else:
        dirty = sorted(n for n, changed in derive.derive_all(repo, dry_run=True).items()
                       if changed)
        behind = max((v for v in derive.stale_artifacts(repo).values() if v is not None),
                     default=0)
        gates["derived_fresh"] = {
            "status": "fail" if dirty else "pass",
            "dirty": dirty,
            "commits_behind": behind,
        }

    if fast:
        gates["input_freshness"] = {"status": "skipped", "reason": "full verification only"}
    else:
        after, error = _sample(repo, item)
        if sample_error or error:
            gates["input_freshness"] = _unavailable(sample_error or error, "retry full verification")
        elif inputs != after:
            gates["input_freshness"] = {
                "status": "fail", "reason": "inputs changed during verification; rerun full verification",
            }
        else:
            gates["input_freshness"] = {"status": "pass"}

    for name in waived:
        if (name in gates and name in WAIVABLE and name not in cfg.required_pending
                and not (name == "drift" and rule_errors)):
            gates[name] = {**gates[name], "status": "waived"}

    policy = pending_policy(cfg, gates, waived)
    hard_fail = [n for n, g in gates.items() if g["status"] == "fail"]
    unproven = [n for n, g in gates.items() if g["status"] == "unavailable"]
    pending = [n for n, g in gates.items() if g["status"] == "pending"]
    # Listed, not hidden. A step somebody declared absent is a claim about the
    # project, and a reader of the report is entitled to disagree with it.
    skipped = [n for n, g in gates.items() if g["status"] == "skipped"]
    incomplete = unproven or policy["blocking_pending"] or policy["policy_error"]
    verdict = "fail" if hard_fail else "unproven" if incomplete else "pass"

    return {
        "format_version": REPORT_VERSION,
        "inputs": inputs,
        "change": item.name,
        "mode": "fast" if fast else "full",
        "commit": gitio.rev_parse(repo, "HEAD"),
        "base": computed.base,
        "gates": {k: gates[k] for k in CONDITIONS if k in gates},
        **policy,
        "waived": sorted(n for n, gate in gates.items() if gate["status"] == "waived"),
        "failing": sorted(hard_fail),
        "unproven": sorted(unproven),
        "pending": sorted(pending),
        "skipped": sorted(skipped),
        "verdict": verdict,
    }


def write_verification(repo: Path, item: Change, report: dict) -> Path:
    target = item.root / VERIFICATION_FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                      encoding="utf-8", newline="\n")
    return target


def read_verification(repo: Path, item: Change) -> dict | None:
    target = item.root / VERIFICATION_FILE
    if not target.is_file():
        return None
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
