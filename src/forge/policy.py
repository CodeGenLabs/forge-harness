"""Deterministic execution profiles and risk-based track requirements."""

from __future__ import annotations

import fnmatch

from . import anchor, gitio, impact, schema, store
from .change import Change
from .config import load_config

_PROFILES = {
    "quick": ("focused tests", "targeted review", "critical evidence"),
    "standard": ("targeted tests", "change review", "critical evidence"),
    "critical": ("targeted and regression tests", "independent review", "full evidence"),
}


def evaluate(item: Change, profile: str | None = None) -> dict:
    """Resolve policy from repository config and the real staged/working diff."""
    cfg = load_config(item.repo)
    execution = cfg.execution
    if not isinstance(execution, dict):
        raise ValueError("execution must be a mapping")
    for key in ("rules", "triggers"):
        values = execution.get(key, [])
        if not isinstance(values, list) or any(not isinstance(x, str) or not x.strip() for x in values):
            raise ValueError(f"execution.{key} must be a list of non-empty strings")
    configured = execution.get("profile", "standard")
    if not isinstance(configured, str) or configured not in _PROFILES:
        raise ValueError("invalid execution.profile in repository config")
    selected = configured if profile is None else profile
    source = "cli" if profile is not None else ("config" if "profile" in execution else "default")
    if selected not in _PROFILES:
        raise ValueError(f"invalid execution profile {selected!r}; choose quick, standard or critical")

    levels = list(_PROFILES)
    if "profile" in execution and levels.index(selected) < levels.index(configured):
        selected, source = configured, "config"

    rules = [
        {"rule": "TDD remains required", "source": "kernel: implement skill"},
        {"rule": "Gate G5 remains required before integration", "source": "kernel: merge gate"},
    ] + [{"rule": rule, "source": f"profile:{selected}"} for rule in _PROFILES[selected]]
    rules += [{"rule": str(rule), "source": f"config:{cfg.source or '.forge/config.yaml'}"}
              for rule in execution.get("rules", [])]

    evidence: list[dict] = []
    required_track = item.track
    if gitio.has_commits(item.repo):
        base = impact.resolve_base(item.repo, item)
        changed = gitio.changed_files(item.repo, base)
        # Include removed paths on renames, even when Git detects a move.
        changed = sorted(set(changed) | set(gitio.git(
            item.repo, "diff", "--no-renames", "--name-only", "-z", base
        ).split("\0")) - {""})
    else:
        changed = gitio.git(item.repo, "ls-files", "--cached", "--others",
                            "--exclude-standard", "-z").split("\0")
    sensitive = []
    for claim in store.load_store(item.repo):
        if claim.is_candidate or claim.status == "retired" or not claim.id.startswith(("ARC-", "API-", "DAT-")):
            continue
        for raw in claim.anchors:
            sensitive.append((claim.id, anchor.parse_anchor(raw)))
    for path in changed:
        if not path or path.startswith(item.relative + "/"):
            continue
        reasons = ["configured trigger " + pattern for pattern in execution.get("triggers", [])
                   if fnmatch.fnmatchcase(path, pattern)]
        reasons.extend("anchored by " + cid for cid, ref in sensitive
                       if ref.path == path or (ref.is_dir and path.startswith(ref.path)))
        if "migrations" in path.lower().split("/")[:-1]:
            reasons.append("migration path")
        if reasons:
            evidence.append({"path": path, "reason": ", ".join(reasons)})
            required_track = "C"

    missing = []
    blockers = []
    if required_track != item.track:
        blockers.append("track C required by risk evidence")
        for artifact in schema.load_schema(item.repo, item.workflow).for_track("C"):
            if artifact.requirement_for("C") == schema.REQUIRED and not any(
                    not item.is_template(f) for f in item.files_for(artifact)):
                missing.append(artifact.generates or artifact.id)
    return {"profile": selected, "profile_source": source, "rules": rules,
            "required_track": required_track, "missing_artifacts": missing,
            "evidence": evidence, "blockers": blockers}
