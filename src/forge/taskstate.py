"""Worktree-local, recoverable execution state for checkbox tasks."""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time

from . import gitio
from .change import Change, _TASK_RE
from .guard import _matches_scope, _scopes

__all__ = ["list_tasks", "transition", "recovery", "active"]

_REQ = re.compile(r"\bREQ-[A-Za-z0-9][A-Za-z0-9_-]*\b")
_BUDGET = re.compile(r"\[budget:\s*(\d+)\]", re.I)



def _read(item: Change) -> list[dict]:
    result = []
    for done, line in item.tasks():
        reqs = list(dict.fromkeys(_REQ.findall(line)))
        scopes = _scopes(line)
        budget = int(_BUDGET.search(line).group(1)) if _BUDGET.search(line) else None
        normalized = " ".join(line.split())
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        result.append({"number": len(result) + 1, "id": digest[:16],
                       "state": "done" if done else "ready", "stage": "done" if done else "ready",
                       "text": line, "requirements": reqs, "scope": list(dict.fromkeys(scopes)),
                       "budget": budget, "digest": digest})
    return result


def _git_dir(repo: Path, common: bool = False) -> Path:
    arg = "--git-common-dir" if common else "--git-dir"
    path = Path(gitio.git(repo, "rev-parse", arg).strip())
    return (repo / path).resolve()


def _paths(item: Change) -> tuple[Path, Path]:
    specific = _git_dir(item.repo) / "forge" / "tasks" / f"{item.name}.json"
    lock = _git_dir(item.repo, True) / "forge" / "tasks.lock"
    return specific, lock


def _owner(item: Change) -> str:
    return str(_git_dir(item.repo))


def _claims_path(item: Change) -> Path:
    return _git_dir(item.repo, True) / "forge" / "task-claims.json"


@contextmanager
def _locked(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            if not handle.read(1):
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"version": 1, "tasks": {}}
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("tasks"), dict):
        raise ValueError("task state is corrupt; manual recovery required")
    for key, record in data["tasks"].items():
        if (not isinstance(record, dict) or record.get("id") != key
                or record.get("stage") not in ("active", "red", "review", "blocked", "done")
                or type(record.get("number")) is not int or record["number"] < 1
                or any(not isinstance(record.get(k), str)
                       for k in ("digest", "branch", "base", "tests_digest", "last_error"))):
            raise ValueError("invalid task checkpoint")
    return data


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".taskstate-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def list_tasks(item: Change) -> list[dict]:
    tasks = _read(item)
    path, _ = _paths(item)
    records = _load(path)["tasks"]
    for task in tasks:
        record = records.get(task["id"])
        if task["state"] != "done" and record and record["stage"] != "done":
            task["stage"] = record["stage"]
            task["state"] = record["stage"] if record["stage"] in ("blocked", "review") else "active"
        del task["digest"]
    return tasks


def active(item: Change) -> int | None:
    path, _ = _paths(item)
    if not path.exists():
        return None
    tasks = list_tasks(item)
    for record in _load(path)["tasks"].values():
        if record["stage"] == "done":
            continue
        number = record.get("number")
        if not number or number > len(tasks) or tasks[number - 1]["id"] != record["id"]:
            raise ValueError("task list changed; inspect checkpoint")
        if tasks[number - 1]["state"] != "done":
            return number
    return None


def _base(item):
    return (gitio.git(item.repo, "branch", "--show-current").strip(),
            gitio.git(item.repo, "rev-parse", "--verify", "HEAD", check=False).strip())


def transition(item: Change, number: int, action: str, evidence: str | None = None,
               error: str | None = None) -> dict:
    allowed = {"start", "red", "block", "resume", "review", "done"}
    if action not in allowed:
        raise ValueError(f"invalid task action: {action}")
    tasks = _read(item)
    if type(number) is not int or number < 1 or number > len(tasks):
        raise ValueError("task number does not exist")
    task = tasks[number - 1]
    if task["state"] == "done":
        raise ValueError("task checkbox is already complete")
    needs_evidence = action in {"red", "review", "done"}
    if needs_evidence and not (evidence or "").strip():
        raise ValueError(f"{action} requires evidence")
    if action == "block" and not (error or evidence or "").strip():
        raise ValueError("block requires an error or evidence reason")
    path, lock = _paths(item)
    with _locked(lock):
        fresh = _read(item)
        if fresh != tasks:
            raise ValueError("tasks changed during acquisition")
        if sum(t["id"] == task["id"] for t in tasks) != 1:
            raise ValueError("ambiguous duplicate task; give each task distinct text")
        state = _load(path)
        records = state["tasks"]
        current = records.get(task["id"])
        branch, head = _base(item)
        if action == "start" and any(r["stage"] != "done" and k != task["id"]
                                    for k, r in records.items()):
            raise ValueError("finish the current task first")
        if current and action != "start":
            if current["stage"] == "done" or current.get("number") != number:
                raise ValueError("task order changed; reselect task")
            if (current["branch"], current["base"]) != (branch, head):
                raise ValueError("branch or base changed; inspect checkpoint")
            if current["stage"] == "blocked" and action != "resume":
                raise ValueError("resume the blocked task first")
            if action == "done" and current["tests_digest"] != _test_digest(item, task):
                raise ValueError("task inputs changed since review")
        if current and current.get("digest") != task["digest"]:
            raise ValueError("task changed; stale checkpoint cannot be updated")
        if action == "start" and current and current.get("stage") not in ("ready", "done"):
            raise ValueError("task already owned in this worktree")
        claims_path = _claims_path(item)
        claims = _load_claims(claims_path)
        claim_key = f"{item.name}:{task['id']}"
        owner = _owner(item)
        claimed_by = claims.get(claim_key)
        if claimed_by and claimed_by != owner:
            raise ValueError("task is active in another worktree")
        if action in {"red", "review", "done", "block"} and not current:
            raise ValueError(f"task must be started before {action}")
        if action == "resume" and (not current or current.get("stage") not in {"red", "blocked", "active"}):
            raise ValueError("task has no resumable checkpoint")
        if action == "review" and current.get("stage") not in {"red", "active"}:
            raise ValueError("task must be active or RED before review")
        if action == "done" and current.get("stage") != "review":
            raise ValueError("task requires review before completion")
        stage = {"start": "active", "red": "red", "block": "blocked", "resume": "active", "review": "review", "done": "done"}[action]
        record = {"number": number, "id": task["id"], "digest": task["digest"], "stage": stage,
                  "updated": int(time.time()), "evidence": (evidence or "").strip(),
                  "last_error": (error or (evidence if action in ("red", "block") else "") or "").strip(), "branch": branch,
                  "base": head, "tests_digest": _test_digest(item, task)}
        if stage == "done":
            records.pop(task["id"], None)
        else:
            records[task["id"]] = record
        if action in {"start", "resume", "red", "block", "review"}:
            claims[claim_key] = owner
        elif action == "done":
            claims.pop(claim_key, None)
        if action == "done":
            _tick(item, number, task["digest"])
        _save(path, state)
        _save_claims(claims_path, claims)
    return {"number": number, "id": task["id"], "stage": stage,
            "state": stage if stage in ("blocked", "review", "done") else "active",
            "evidence": record["evidence"], "last_error": record["last_error"]}


def _tick(item: Change, number: int, digest: str) -> None:
    path = item.root / "tasks.md"
    text = path.read_bytes().decode("utf-8")
    fresh = _read(item)
    if number > len(fresh) or fresh[number - 1]["digest"] != digest:
        raise ValueError("task list changed; stale checkpoint cannot complete")
    count = 0
    lines = []
    for line in text.splitlines(keepends=True):
        match = _TASK_RE.match(line.rstrip("\r\n"))
        if match:
            count += 1
            if count == number:
                if match.group("mark").lower() == "x":
                    raise ValueError("task checkbox is already complete")
                pos = match.start("mark")
                line = line[:pos] + "x" + line[pos+1:]
        lines.append(line)
    if count < number:
        raise ValueError("task list changed before completion")
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write("".join(lines).encode("utf-8"))
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def recovery(item: Change) -> dict:
    path, _ = _paths(item)
    try:
        data = _load(path)
    except (OSError, ValueError) as exc:
        return {"task": None, "last_error": str(exc), "action": "inspect checkpoint", "valid": False}
    tasks = _read(item)
    branch, head = _base(item)
    seen = {t["id"] for t in tasks}
    stale = next((r for key, r in data["tasks"].items()
                  if key not in seen and r.get("stage") != "done"), None)
    if stale:
        return {"task": None, "last_error": stale.get("last_error") or "task inputs changed",
                "action": "reselect task", "valid": False}
    for task in tasks:
        record = data["tasks"].get(task["id"])
        if not record or record.get("stage") == "done":
            continue
        valid = (record.get("number") == task["number"] and record.get("digest") == task["digest"] and record.get("branch") == branch
                 and record.get("base") == head and record.get("tests_digest") == _test_digest(item, task))
        stage = record.get("stage")
        return {"task": task["number"], "last_error": record.get("last_error") or None,
                "action": "rerun tests" if not valid else "resume" if stage in {"red", "blocked", "active"} else "review",
                "valid": valid}
    return {"task": None, "last_error": None, "action": "start task", "valid": True}


def _load_claims(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or any(not isinstance(v, str) for v in value.values()):
            raise ValueError("invalid task claim registry")
        return value
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"task claim registry is corrupt: {exc}") from exc


def _save_claims(path: Path, claims: dict) -> None:
    _save(path, claims)


def _test_digest(item: Change, task: dict) -> str:
    """Bind the checkpoint to scoped files, including modified and new tests."""
    digest = hashlib.sha256()
    paths = gitio.git(item.repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for rel in sorted(set(paths.split("\0"))):
        if not rel or not any(_matches_scope(rel, pattern) for pattern in task["scope"]):
            continue
        path = item.repo / rel
        if path.is_file() and path.resolve().is_relative_to(item.repo.resolve()):
            digest.update(rel.encode("utf-8") + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()
