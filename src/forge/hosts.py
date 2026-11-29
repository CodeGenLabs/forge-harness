"""A second host costs a manifest, not a port - stated as a table you can read.

OPEN_QUESTIONS.md Q12 chose one host for v1 "structured so a second is cheap",
against Superpowers' eight plugin manifests and ~15KB of sync script, and Spec
Kit's bash, PowerShell *and* Python copies of every script. The bet was that
keeping the mechanism in a CLI and the procedures in plain markdown makes the
second host a manifest.

This file is where that bet is either true or exposed. Adding a host is adding
an entry to `HOSTS`, and if a host ever needs more than an entry - a rewritten
skill, a host-specific branch in the kernel - the bet was wrong and the cost
should be paid visibly here rather than spread through the skills.

The audit that made this honest: six of the seven skills named no host feature,
and `bootstrap` told the reader to fan out across subagents - a mechanism where
it meant an outcome. `skill.host_specific` now checks that, because a rule that
holds because somebody looked once is not a rule.

**Nothing here writes a format this project has not seen.** Each entry says
where a host reads from and in what shape, and the two here are the two that
could be verified: a pointer file, and the layout `forge init` already writes.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from . import skills

__all__ = ["Host", "HOSTS", "GLOBAL_HOSTS", "export", "export_global", "MARKER_START", "MARKER_END"]

MARKER_START = "<!-- forge:skills -->"
MARKER_END = "<!-- /forge:skills -->"

_SECTION_RE = re.compile(
    re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END), re.S)


@dataclass(frozen=True)
class Host:
    name: str
    #: Where this host looks. A single file means a pointer that is merged
    #: into whatever is already there; a directory means the skills are copied.
    target: str
    kind: str                    # "pointer" | "copy"
    note: str


HOSTS = {
    # A pointer file several agent runtimes read, and one this project has seen
    # in the wild: the monorepo of run 3 carries one. Merged rather than
    # overwritten, because it is usually the project's own file first.
    "agents-md": Host(
        name="agents-md", target="AGENTS.md", kind="pointer",
        note="a marked section in AGENTS.md, pointing at the skill files"),
    # Claude Code reads skills from `.claude/skills/<name>/SKILL.md`.
    "claude": Host(
        name="claude", target=".claude/skills", kind="copy",
        note="the skills copied to .claude/skills/<name>/SKILL.md"),
    # Codex reads project instructions from AGENTS.md.
    "codex": Host(
        name="codex", target="AGENTS.md", kind="pointer",
        note="alias for agents-md: a marked section in AGENTS.md"),
    # Antigravity reads project skills from `.agent/skills/<name>/SKILL.md`.
    "antigravity": Host(
        name="antigravity", target=".agent/skills", kind="copy",
        note="the skills copied to .agent/skills/<name>/SKILL.md"),
    # The layout `forge init` already writes, offered under its own name so a
    # host reading that path gets it without a second convention.
    "forge": Host(
        name="forge", target=skills.SKILLS_DIR, kind="copy",
        note="the skills copied to .forge/skills/<name>/SKILL.md"),
}

#: User-level global customization directories so skills can be installed once
#: per machine instead of copied into every repository folder.
GLOBAL_HOSTS = {
    "antigravity": Host(
        name="antigravity", target=".gemini/config/skills", kind="copy",
        note="global skills in ~/.gemini/config/skills/<name>/SKILL.md"),
    "claude": Host(
        name="claude", target=".claude/skills", kind="copy",
        note="global skills in ~/.claude/skills/<name>/SKILL.md"),
    "codex": Host(
        name="codex", target=".codex/AGENTS.md", kind="pointer",
        note="global instructions in ~/.codex/AGENTS.md"),
    "agents-md": Host(
        name="agents-md", target=".codex/AGENTS.md", kind="pointer",
        note="global instructions in ~/.codex/AGENTS.md"),
}


def _section(found: list[skills.Skill], root: Path, repo: Path) -> str:
    """The manifest body: what each skill is, and where to read it."""
    try:
        where = root.relative_to(repo).as_posix()
    except ValueError:
        # The packaged set, because this project has no `.forge/skills/`. Say
        # so rather than printing an absolute path from somebody's machine.
        where = "the kernel's packaged skills (`forge skill read <name>`)"

    lines = [
        MARKER_START,
        "## forge skills",
        "",
        "Procedures for working in this repository. Each is plain markdown with "
        "no host-specific",
        f"syntax; the mechanism lives in the `forge` CLI. Read them in `{where}`.",
        "",
        "| Skill | Phase | What it is for |",
        "|---|---|---|",
    ]
    for skill in sorted(found, key=lambda s: (s.phase, s.name)):
        summary = " ".join((skill.description or "").split())
        lines.append(f"| `{skill.name}` | {skill.phase or '-'} | {summary} |")
    lines += [
        "",
        "Start at `forge` for any request that will change this repository; it "
        "picks the track",
        "and hands off. `forge status` says where an open change is.",
        "",
        "### Operating Rules",
        "",
        "- **Workspace Isolation:** All spec and code changes must occur on a dedicated feature branch or worktree. Never modify code or open changes directly on `main` or `master`.",
        "- **Adaptive Clarify Gate:** Read repo context first (`forge status`). If requirements, scope, or trade-offs are ambiguous, pause and ask 3-5 targeted multiple-choice questions with recommended defaults and lock In-Scope / Out-of-Scope before writing `spec/` or `tasks.md`.",
        "- **Open Changes:** Always run `forge change new \"<title>\" --track <A|B|C> --branch` to ensure an isolated branch is created.",
        "- **TDD Discipline:** Write failing tests first before modifying implementation code (`@covers REQ-...`).",
        "- **Fast Dev Loop (per prompt):** Run only targeted tests for touched files (or `forge check --fast` / `forge verify --fast`) while iterating. Defer `forge sync derived` and full `forge verify` until merging.",
        "- **Post-Implementation Evidence & Guide:** After tasks pass, run `forge evidence plan --change <N>` and confirm scope (`P0 Critical` / `Full Matrix` / `Skip`) plus optional `forge evidence publish` (`docs/guides/<capability>.md`).",
        "- **Merge Gate & G5:** Before merging into `main`, run `forge sync derived`, full `forge verify --change <N>`, `forge check`, and `forge drift --store` once, then stop and ask the user whether to merge locally, push/open a PR, or keep the branch.",
        MARKER_END,
    ]
    return "\n".join(lines) + "\n"


def _antigravity_rules() -> str:
    return (
        "# Forge Harness Operating Rules for Antigravity\n\n"
        "Operating rules for working in this repository with Google Antigravity.\n\n"
        "- **Unified Entrypoint (/forge):** All changes must start with `/forge <goal>` or `forge`.\n"
        "- **Adaptive Clarify Gate:** Read codebase context first (`forge status`). If requirements, boundaries, "
        "or trade-offs are ambiguous, pause and ask 3-5 targeted multiple-choice questions with recommended defaults "
        "and lock In-Scope / Out-of-Scope before writing `spec/` and `tasks.md`.\n"
        "- **Clarified Preparation & Single Decision Gate:** Once intent is clear, chain `investigate`, "
        "`spec/`, and `tasks.md` (with File Map and Out-of-Scope), present one unified plan, and ask for execution "
        "strategy: Sequential (Single Agent) vs Parallel (`/swarm` or Multi Subagents).\n"
        "- **Fast Dev Loop (Per Prompt):** Execute tasks in `tasks.md` with strict TDD (Red -> Green -> Refactor) "
        "`@covers REQ-...` tags using targeted tests and `forge check --fast`. Do not run full "
        "`forge verify` or `forge sync derived` after every prompt on feature branches.\n"
        "- **Post-Implementation Evidence & Living Guide:** After tasks pass, run `capture-evidence` autonomously: "
        "run `forge evidence plan --change <n>`, then capture 3-5 representative P0 cases (via `--cases`/`--max`, "
        "preferring headless Playwright over interactive browser sessions; fallback to built-in browser when needed) "
        "walking primary flows from the entry point across Desktop (`1440x900`) and Mobile (`375x812`), OR record "
        "`forge evidence init --change <n> --mode skip --reason \"<category>: <why>\"` using one of `non-visual`, "
        "`repetitive-pattern`, `trivial-tweak`, or `env-blocked`. Fix in-scope UI defects with a regression test, "
        "log out-of-scope defects under `## Incidental Findings` for Gate G5, verify via `forge evidence check --change <n>`, "
        "and run `forge evidence publish --change <n>` for new user-facing capabilities.\n"
        "- **Workspace Isolation:** All changes must occur on a dedicated feature branch "
        "(`forge change new \"<title>\" --track <A|B|C> --branch`). Never modify code directly on `main` or `master`.\n"
        "- **Merge Gate & Integration Gate (G5):** Run `forge sync derived`, full `forge verify --change <n>`, "
        "`forge check`, and `forge drift --store` once when ready to integrate into `main`, then stop and ask "
        "the user whether to merge locally, create a PR, or keep the branch (surfacing any `## Incidental Findings` "
        "with a ready `--workflow bugfix` suggestion).\n\n"
        "## Swarm Execution Protocol (/swarm)\n\n"
        "When executing in Parallel via `/swarm`:\n\n"
        "- **Trigger Threshold (User-Triggered):** `/swarm` is user-triggered (cannot be auto-invoked by an agent). "
        "At the Decision Gate, whenever >= 3 tasks have disjoint `[scope: ...]` boundaries (or for Bootstrap Pass 2 "
        "`docs/system/candidates/<topic>.md` and Track C read-only investigation), proactively suggest `/swarm` with a "
        "ready-to-paste `/swarm ...` command for the user. If the user selects Parallel without invoking `/swarm`, "
        "execute via standard subagents instead. Do not suggest `/swarm` for Track A probes or small sequential Track B changes.\n"
        "- **Wave Ordering & Workspace Isolation:** Execute `[BLOCKING]` tasks sequentially first. Run concurrent "
        "code-editing workers in isolated `workspace: \"share\"` working copies with disjoint file scopes; run "
        "read-only investigators and `@verifier` in `workspace: \"inherit\"`.\n"
        "- **Single Writer for Harness Metadata:** Only the Coordinator modifies `changes/<n>/tasks.md`, "
        "`changes/<n>/impact.md`, and `docs/system/derived/`. Workers edit only source and test files inside their "
        "assigned scope (with `# @covers REQ-...` tests) and post diff summaries plus touched claims on the shared message board.\n"
        "- **Adversarial @verifier & Safe Landing:** Pair every implementation wave with an independent `@verifier` "
        "(cross-model recommended) to audit diffs, verify TDD/`@covers`, and run targeted tests + `forge check --fast`. "
        "Always land/merge approved worker changes onto the feature branch before removing (`kill`) any worker so isolated workspaces are never lost.\n"
        "- **Post-Merge Evidence & Human Gates:** After landing worker changes onto the feature branch, run autonomous "
        "`capture-evidence` (Desktop `1440x900` + Mobile `375x812` capture or explicit 4-category skip + `forge evidence check`) "
        "before full `forge verify --change <n> --sync`. Never bypass G1, G4, or G5, and stop at Gate G5.\n"
    )


def export(repo: Path, host: str) -> tuple[str, list[str]]:
    """Write the manifest for *host*. Returns (what happened, paths written)."""
    if host not in HOSTS:
        raise KeyError(host)
    target = HOSTS[host]
    root = skills.skills_root(repo)
    if target.kind == "copy":
        # Enumerated from the kernel's set, not the project's. Sourcing the
        # bytes from the kernel fixed a stale copy; it does not help a copy
        # that is simply short, because a skill the project has never had is
        # not in the list being walked. A repository adopted at an older
        # version would then stay one skill behind for as long as it kept a
        # local copy - the longer a project runs, the further behind it gets.
        found = [s for s in _load_packaged_skills() if not s.parse_error]
        # From the kernel's own set, never from the project's copy. `export`
        # with a copy target means "put the shipped skills where this host
        # reads them" - sourcing from the local copy would copy it onto itself
        # and report `unchanged` on the exact repository whose copy was stale,
        # which is where this was found.
        target_dir = target.target
        base_dir = ".agents" if (repo / ".agents").is_dir() and not (repo / ".agent").is_dir() else ".agent"
        if host == "antigravity":
            target_dir = f"{base_dir}/skills"
        written: list[str] = []
        for skill in found:
            source_dir = skills.PACKAGED_SKILLS / skill.name
            if not (source_dir / "SKILL.md").is_file():
                continue
            # The skill's directory, not just its SKILL.md: references and
            # scripts it links to travel with it.
            for relative in ["SKILL.md", *map(str, skills.companion_files(source_dir))]:
                destination = repo / target_dir / skill.name / relative
                body = (source_dir / relative).read_text(encoding="utf-8")
                if destination.is_file() and destination.read_text(encoding="utf-8") == body:
                    continue
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(body, encoding="utf-8", newline="\n")
                written.append(destination.relative_to(repo).as_posix())

        if host == "antigravity":
            rule_dest = repo / base_dir / "rules" / "forge.md"
            rule_body = _antigravity_rules()
            if not (rule_dest.is_file() and rule_dest.read_text(encoding="utf-8") == rule_body):
                rule_dest.parent.mkdir(parents=True, exist_ok=True)
                rule_dest.write_text(rule_body, encoding="utf-8", newline="\n")
                written.append(rule_dest.relative_to(repo).as_posix())

        return ("copied" if written else "unchanged"), written

    found = [s for s in skills.load_skills(repo) if not s.parse_error]
    if not found:
        return "no skills", []
    section = _section(found, root, repo)
    path = repo / target.target
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if _SECTION_RE.search(existing):
        # Replaced in place, so the project's own prose above and below it
        # survives. A manifest that overwrites somebody's AGENTS.md is a
        # manifest they delete.
        updated = _SECTION_RE.sub(lambda _: section.rstrip("\n"), existing)
    elif existing.strip():
        updated = existing.rstrip("\n") + "\n\n" + section
    else:
        updated = section
    if updated == existing:
        return "unchanged", []
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated, encoding="utf-8", newline="\n")
    return ("updated" if existing else "written"), [target.target]


def _load_packaged_skills() -> list[skills.Skill]:
    out: list[skills.Skill] = []
    if not skills.PACKAGED_SKILLS.is_dir():
        return out
    for path in sorted(skills.PACKAGED_SKILLS.glob("*/SKILL.md")):
        skill = skills.parse_skill(
            path.read_text(encoding="utf-8", errors="replace"),
            f"<packaged>/{path.parent.name}/SKILL.md",
        )
        if not skill.parse_error:
            out.append(skill)
    return out


def export_global(host: str, home: Path | None = None) -> tuple[str, list[str]]:
    """Install packaged skills into the user-level global directory for *host*."""
    if host not in GLOBAL_HOSTS:
        raise KeyError(host)
    user_home = (home or Path.home()).resolve()
    target = GLOBAL_HOSTS[host]
    found = _load_packaged_skills()
    if not found:
        return "no skills", []

    if target.kind == "copy":
        written: list[str] = []
        for skill in found:
            source_dir = skills.PACKAGED_SKILLS / skill.name
            if not (source_dir / "SKILL.md").is_file():
                continue
            for relative in ["SKILL.md", *map(str, skills.companion_files(source_dir))]:
                destination = user_home / target.target / skill.name / relative
                body = (source_dir / relative).read_text(encoding="utf-8")
                if destination.is_file() and destination.read_text(encoding="utf-8") == body:
                    continue
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(body, encoding="utf-8", newline="\n")
                written.append(f"~/{destination.relative_to(user_home).as_posix()}")

        if host == "antigravity":
            rule_dest = user_home / ".gemini/config/rules/forge.md"
            rule_body = _antigravity_rules()
            if not (rule_dest.is_file() and rule_dest.read_text(encoding="utf-8") == rule_body):
                rule_dest.parent.mkdir(parents=True, exist_ok=True)
                rule_dest.write_text(rule_body, encoding="utf-8", newline="\n")
                written.append(f"~/{rule_dest.relative_to(user_home).as_posix()}")

        return ("copied" if written else "unchanged"), written

    section = _section(found, skills.PACKAGED_SKILLS, user_home)
    path = user_home / target.target
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if _SECTION_RE.search(existing):
        updated = _SECTION_RE.sub(lambda _: section.rstrip("\n"), existing)
    elif existing.strip():
        updated = existing.rstrip("\n") + "\n\n" + section
    else:
        updated = section
    if updated == existing:
        return "unchanged", []
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated, encoding="utf-8", newline="\n")
    return ("updated" if existing else "written"), [f"~/{target.target}"]

