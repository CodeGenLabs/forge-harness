"""Pre-execution command safety and task file-scope guard checks.

Inspired by pre-execution guardrails (`@deepseek-harness/guard`) and designed
for Forge's deterministic kernel:
1. `check_command`: catches destructive git/filesystem commands (`git reset --hard`,
   `git push --force`, `git clean -fd`, root/store `rm -rf`) and direct `git commit`
   on protected `main`/`master` before a shell command runs.
2. `check_paths`: checks one unfinished task in the current worktree.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path, PureWindowsPath

from . import gitio
from .change import Change
from .config import load_config

__all__ = ["check_command", "check_paths", "parse_task_scopes"]

_SCOPE_RE = re.compile(r"\[scope:\s*([^\]]+)\]", re.I)

_DESTRUCTIVE_PATTERNS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (
        re.compile(r"\bgit\s+reset\s+--hard\b"),
        "git reset --hard discards uncommitted work irrecoverably",
        "stash or commit work on a branch instead of resetting --hard",
    ),
    (
        re.compile(r"\bgit\s+push\b(?=.*(?:\s--force(?!-with-lease|-if-includes)\b|\s-[a-zA-Z]*f\b))"),
        "force-pushing rewrites remote history",
        "push to a feature branch without --force, or use --force-with-lease when explicitly approved",
    ),
    (
        re.compile(r"\bgit\s+clean\b(?=.*(?:\s-[a-zA-Z]*f|\s--force\b))"),
        "git clean -f permanently deletes untracked files",
        "remove specific temporary files explicitly rather than running git clean -f",
    ),
    (
        re.compile(
            r"\brm\s+(?:-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*|-[a-zA-Z]*f[a-zA-Z]*r[a-zA-Z]*)"
            r"\s+(?:/|\*|\.(?:\s|$)|\.git\b|\.forge\b|docs/system\b|src\b)"
        ),
        "recursive forced deletion targets repository root, git metadata, or claim store",
        "narrow the path to a specific scratch or build file",
    ),
)

_GIT_COMMIT_RE = re.compile(r"\bgit\s+commit\b")


def check_command(repo: Path, cmd: str, issue) -> list:
    """Validate a shell command string before execution."""
    issues = []
    text = cmd.strip()
    if not text:
        return issues

    for pattern, reason, fix in _DESTRUCTIVE_PATTERNS:
        if pattern.search(text):
            issues.append(issue(
                "ERROR",
                "guard.destructive_command",
                ".",
                f"blocked destructive command `{text}`: {reason}",
                fix,
            ))

    if _GIT_COMMIT_RE.search(text) and gitio.is_repo(repo):
        cfg = load_config(repo)
        branch = gitio.current_branch(repo)
        is_wt = gitio.is_worktree(repo)
        if cfg.protect_main and branch in ("main", "master") and not is_wt:
            issues.append(issue(
                "ERROR",
                "guard.protected_branch",
                ".forge/config.yaml",
                f"direct `git commit` on protected branch `{branch}` is blocked when `protect_main: true`",
                "switch to a change branch (`forge change new <title> --branch` or `git checkout -b change/<slug>`) before committing",
            ))

    return issues


def _scopes(text: str) -> list[str]:
    scopes = []
    for match in _SCOPE_RE.finditer(text):
        for raw in match.group(1).split(","):
            pattern = raw.strip().strip("`'\"").replace("\\", "/").removeprefix("./")
            if pattern and pattern not in scopes:
                scopes.append(pattern)
    return scopes


def _selection_file(item: Change) -> Path:
    # --git-dir is worktree-specific, unlike --git-common-dir.
    directory = gitio.git(item.repo, "rev-parse", "--git-dir").strip()
    return item.repo / directory / "forge" / "active" / f"{item.name}.json"


def _active_task(item: Change, number: int | None) -> tuple[dict, list[str]]:
    tasks = item.tasks()
    saved = None
    if number is None:
        try:
            saved = json.loads(_selection_file(item).read_text(encoding="utf-8"))
        except FileNotFoundError:
            pending = [i for i, (done, _) in enumerate(tasks, 1) if not done]
            if len(pending) != 1:
                raise ValueError("select one unfinished task") from None
            number = pending[0]
        else:
            if not isinstance(saved, dict) or type(saved.get("task")) is not int:
                raise ValueError("invalid worktree task selection")
            number = saved["task"]
    if not 1 <= number <= len(tasks):
        raise ValueError(f"task {number} does not exist")
    done, text = tasks[number - 1]
    if done:
        raise ValueError(f"task {number} is complete")
    state = {"version": 1, "change": item.name, "task": number,
             "digest": hashlib.sha256(text.encode("utf-8")).hexdigest()}
    if saved is not None and state != saved:
        raise ValueError("saved task has changed or moved")
    scopes = _scopes(text)
    if not scopes:
        raise ValueError(f"task {number} has no [scope: ...] declaration")
    return state, scopes


def _save_selection(item: Change, state: dict) -> None:
    target = _selection_file(item)
    target.parent.mkdir(parents=True, exist_ok=True)
    out = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
    temporary = Path(out.name)
    try:
        with out:
            out.write(json.dumps(state, sort_keys=True).encode("utf-8"))
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def parse_task_scopes(item: Change) -> list[str]:
    """Return only the current task's scope. No valid selection grants no paths."""
    try:
        return _active_task(item, None)[1]
    except (OSError, ValueError, gitio.GitError):
        return []


def _matches_scope(path: str, pattern: str) -> bool:
    """Match glob segments from the repository root. Only ** crosses slashes."""
    parts = path.split("/")
    if pattern.endswith("/"):
        pattern += "**"
    # Each position is a count of consumed path segments. ** may consume zero.
    positions = {0}
    for segment in pattern.split("/"):
        if not positions:
            return False
        if segment == "**":
            positions = set(range(min(positions), len(parts) + 1))
        else:
            positions = {i + 1 for i in positions
                         if i < len(parts) and fnmatch.fnmatch(parts[i], segment)}
    return len(parts) in positions


def _normalize_path(repo: Path, raw: str) -> str:
    raw = raw.replace("\\", "/")
    candidate = Path(raw)
    if not raw or (PureWindowsPath(raw).drive and not candidate.is_absolute()):
        raise ValueError("empty or foreign drive path")
    root = repo.resolve()
    rel = (root / candidate).resolve().relative_to(root)
    if not rel.parts or any(part.lower() == ".git" for part in rel.parts):
        raise ValueError("repository root or Git metadata")
    return rel.as_posix()


def check_paths(repo: Path, paths: list[str], item: Change | None, issue,
                *, task: int | None = None, persist: bool = True) -> list:
    """Validate the whole request before replacing any saved selection."""
    if item is None:
        return [issue("ERROR", "guard.change_required", ".",
                      "path checks require one open change", "specify --change <id>")]
    issues = []
    ordinary = []
    for raw in paths:
        try:
            rel = _normalize_path(repo, raw)
        except (ValueError, OSError, RuntimeError):
            issues.append(issue("ERROR", "guard.out_of_scope", raw,
                                "invalid path or outside the repository",
                                "use a file inside the repository"))
            continue
        if rel != item.relative and not rel.startswith(item.relative + "/"):
            ordinary.append(rel)
    if not ordinary and task is None:
        return issues

    try:
        from . import taskstate
        current = taskstate.active(item)
        if current is not None and task not in (None, current):
            raise ValueError(f"task {current} is already active")
        state, scopes = _active_task(item, current if current is not None else task)
        for rel in ordinary:
            if not any(_matches_scope(rel, pattern) for pattern in scopes):
                issues.append(issue(
                    "ERROR", "guard.out_of_scope", rel,
                    f"{rel} is outside task {state['task']} ({', '.join(scopes)})",
                    f"check {item.relative}/tasks.md and select the intended task with --task N",
                ))
        if task is not None and persist and not issues:
            _save_selection(item, state)
    except (ValueError, OSError, gitio.GitError) as exc:
        issues.append(issue(
            "ERROR", "guard.task_required", f"{item.relative}/tasks.md", str(exc),
            f"choose an unfinished scoped task: forge guard --change {item.number} --task N "
            "(count all checkboxes starting at 1)",
        ))
    return issues
