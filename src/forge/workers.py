"""Execute one explicitly authorized wave. All worktrees remain recoverable."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile
import uuid

from . import gitio, taskstate, waves
from .guard import _matches_scope


def _execute(path, command, timeout, env):
    try:
        return subprocess.run(command, cwd=path, env=env, timeout=timeout,
                              stdin=subprocess.DEVNULL, capture_output=True).returncode
    except (subprocess.TimeoutExpired, OSError) as exc:
        return type(exc).__name__


def _clean(repo, base):
    return (gitio.rev_parse(repo, "HEAD") == base
            and not gitio.git(repo, "status", "--porcelain", "-uall"))


def run(item, command, check, *, parallel=False, host_allowed=False, timeout=900):
    if not parallel or not host_allowed:
        raise ValueError("parallel execution requires explicit selection and host permission")
    if not command or not check or timeout <= 0:
        raise ValueError("worker command, test command and positive timeout required")
    repo = item.repo
    base = gitio.rev_parse(repo, "HEAD")
    branch = gitio.git(repo, "branch", "--show-current").strip()
    if not _clean(repo, base) or not gitio.git(repo, "ls-files", "--", item.relative+"/tasks.md"):
        raise ValueError("commit the task plan and start with a clean worktree")
    plan = waves.plan(item)
    if not plan["waves"] or plan["blocked"]:
        raise ValueError("no ready wave or unresolved task ownership")
    group = [plan["tasks"][i-1] for i in plan["waves"][0]]
    if any(not t["budget"] or not t["scope"] for t in group):
        raise ValueError("each worker needs a scope and a positive file budget")
    token = uuid.uuid4().hex[:12]
    folder = Path(tempfile.mkdtemp(prefix="forge-wave-"))
    manifest = taskstate._git_dir(repo) / "forge" / "waves" / (token+".json")
    report: dict = dict(status="preparing", base=base, manifest=str(manifest), workers=[])
    def save(status, reason=""):
        report.update(status=status, reason=reason)
        taskstate._save(manifest, report)
        return report
    def unchanged():
        return _clean(repo, base) and gitio.git(repo, "branch", "--show-current").strip() == branch

    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in ("PYTHONPATH", "PYTHONHOME")}
    def execute(w):
        path = Path(w["path"])
        data = dict(env, FORGE_TASK=str(w["task"]), FORGE_BASE=base, FORGE_BUDGET=str(w["budget"]),
                    FORGE_SCOPE=",".join(w["scope"]), FORGE_CHANGE=item.name)
        w["exit"] = _execute(path, command, timeout, data)
        changed = set(gitio.git(path, "diff", "--no-renames", "--name-only", "-z", base).split("\0"))
        changed.update(gitio.git(path, "ls-files", "--others", "--exclude-standard", "-z").split("\0"))
        changed.discard("")
        w["files"] = sorted(changed)
        if (w["exit"] != 0 or not changed or len(changed) > w["budget"]
                or gitio.git(path, "branch", "--show-current").strip()
                or gitio.rev_parse(path, "HEAD") != base
                or any(not any(_matches_scope(p, scope) for scope in w["scope"]) for p in changed)):
            w["blocked"] = True
            return
        gitio.git(path, "add", "-A")
        gitio.git(path, "commit", "-qm", f"Wave {token} task {w['task']}")
        w["commit"] = gitio.rev_parse(path, "HEAD")

    try:
        save("preparing")
        for task in group:
            path = folder / str(task["number"])
            gitio.git(repo, "worktree", "add", "--detach", str(path), base)
            report["workers"].append(dict(task=task["number"], id=task["id"], path=str(path),
                                          base=base, budget=task["budget"], scope=task["scope"]))
            save("preparing")
        save("running")
        with ThreadPoolExecutor(max_workers=min(8,len(group))) as pool:
            list(pool.map(execute, report["workers"]))
        if any(w.get("blocked") for w in report["workers"]):
            return save("blocked", "worker failure, empty patch, scope, budget or HEAD violation")
        if not unchanged():
            return save("blocked", "base or worktree changed before integration")
        target = folder / "integration"
        integration = "codex/wave-"+token
        report.update(integration=str(target), branch=integration)
        save("integrating")
        gitio.git(repo, "worktree", "add", "-b", integration, str(target), base)
        for w in report["workers"]:
            if not unchanged():
                return save("blocked", "base changed")
            gitio.git(target, "cherry-pick", w["commit"])
        tested_head = gitio.rev_parse(target, "HEAD")
        report["test_exit"] = _execute(target, check, timeout, env)
        if report["test_exit"] != 0 or not unchanged() or not _clean(target, tested_head):
            return save("blocked", "integration tests failed or inputs changed")
        report["commit"] = gitio.rev_parse(target, "HEAD")
        return save("tested")
    except (OSError, gitio.GitError) as exc:
        return save("blocked", str(exc))
