"""Q12's bet, made falsifiable: a second host costs a manifest, not a port.

OPEN_QUESTIONS.md Q12 chose one host for v1 "structured so a second is cheap",
against Superpowers' eight plugin manifests plus ~15KB of sync script. The bet
rests on one consequence it names: **a skill must never depend on a
host-specific feature**.

That held for six of the seven skills. `bootstrap` told its reader to fan out
across subagents - a mechanism where it meant an outcome, and one a host
without subagents cannot follow. `skill.host_specific` exists so the next one
is caught by a check rather than by somebody remembering to look.
"""

from __future__ import annotations

import shutil

import pytest

from forge import hosts, skills
from forge.cli import main


@pytest.fixture
def project(repo):
    repo.write("src/app.py", "def go():\n    return 1\n")
    main(["init", "--repo", str(repo.root)])
    repo.commit("a scaffolded project")
    return repo


# ---------------------------------------------------------------------------
# The rule the bet rests on
# ---------------------------------------------------------------------------

def test_every_shipped_skill_is_host_neutral():
    """The audit, kept. Six of seven passed it the first time it was run."""
    from pathlib import Path

    found = skills.load_skills(Path("."))
    assert found, "the packaged skills must be loadable from this repository"
    offenders = {
        s.name: skills._HOST_SPECIFIC_RE.findall(s.body)
        for s in found if skills._HOST_SPECIFIC_RE.search(s.body)
    }
    assert offenders == {}


@pytest.mark.parametrize("phrase", [
    "one subagent per topic",
    "ask Claude to summarise",
    "register an MCP server",
    "add a slash command",
])
def test_the_rule_catches_a_host_feature(phrase):
    assert skills._HOST_SPECIFIC_RE.search(phrase)


@pytest.mark.parametrize("phrase", [
    "the agent writes the file",
    "a subagenda item",
    "the model decides",
    "run the command",
])
def test_the_rule_leaves_ordinary_prose_alone(phrase):
    """`agent` and `model` are deliberately absent: a skill is written for an
    agent, and saying so is not a dependency on one host."""
    assert not skills._HOST_SPECIFIC_RE.search(phrase)


# ---------------------------------------------------------------------------
# The manifest
# ---------------------------------------------------------------------------

def test_a_pointer_manifest_names_every_skill(project):
    outcome, written = hosts.export(project.root, "agents-md")
    assert outcome == "written" and written == ["AGENTS.md"]

    text = (project.root / "AGENTS.md").read_text(encoding="utf-8")
    for skill in skills.load_skills(project.root):
        assert f"`{skill.name}`" in text


# @covers REQ-host-skill-command
@pytest.mark.parametrize("host", ["agents-md", "codex"])
def test_packaged_pointer_command_runs(tmp_path, host, capsys):
    hosts.export(tmp_path, host)
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    spans = [span for line in text.splitlines() for span in line.split("`")[1::2]]
    assert "forge skill show <name>" in spans
    command = next(span for span in spans if span.startswith("forge skill show "))
    args = command.split()[1:-1]
    assert main([*args, "investigate", "--repo", str(tmp_path)]) == 0
    assert "name: investigate" in capsys.readouterr().out
    assert main([*args, "nonesuch", "--repo", str(tmp_path)]) != 0
    assert "no skill named 'nonesuch'" in capsys.readouterr().err


# @covers REQ-host-skill-command
def test_pointer_preserves_local_skill_path(tmp_path):
    shutil.copytree(skills.PACKAGED_SKILLS / "investigate",
                    tmp_path / skills.SKILLS_DIR / "investigate")
    hosts.export(tmp_path, "agents-md")
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "`.forge/skills`" in text
    assert "forge skill show <name>" not in text


def test_it_merges_into_a_file_the_project_already_owns(project):
    """A manifest that overwrites somebody's AGENTS.md is a manifest they
    delete. The monorepo this was exercised on carries its own, in Vietnamese."""
    target = project.root / "AGENTS.md"
    target.write_text("# AGENTS.md\n\nNhững điều quan trọng nhất.\n",
                      encoding="utf-8", newline="\n")

    hosts.export(project.root, "agents-md")
    text = target.read_text(encoding="utf-8")
    assert "Những điều quan trọng nhất." in text
    assert hosts.MARKER_START in text


def test_re_exporting_replaces_the_section_and_nothing_else(project):
    target = project.root / "AGENTS.md"
    target.write_text("# Ours\n\nkeep me\n", encoding="utf-8", newline="\n")
    hosts.export(project.root, "agents-md")
    first = target.read_text(encoding="utf-8")

    assert hosts.export(project.root, "agents-md")[0] == "unchanged"
    assert target.read_text(encoding="utf-8") == first
    assert first.count(hosts.MARKER_START) == 1
    assert "keep me" in first


def test_a_copy_host_writes_the_kernels_skills(project):
    outcome, written = hosts.export(project.root, "forge")
    # `forge init` already wrote them, so there is nothing to do.
    assert outcome == "unchanged" and written == []


def test_a_copy_host_refreshes_a_stale_local_skill(project):
    """`forge init` copies the skills out and they drift in silence. Sourcing
    from the local copy would copy it onto itself and report `unchanged` on
    exactly the repository whose copy was stale."""
    local = project.root / skills.SKILLS_DIR / "bootstrap" / "SKILL.md"
    local.write_text(local.read_text(encoding="utf-8") + "\nan edit\n",
                     encoding="utf-8", newline="\n")

    outcome, written = hosts.export(project.root, "forge")
    assert outcome == "copied"
    assert written == [f"{skills.SKILLS_DIR}/bootstrap/SKILL.md"]
    assert "an edit" not in local.read_text(encoding="utf-8")


def test_a_copy_host_installs_a_skill_the_local_set_never_had(project):
    """The stale case above fixed where the bytes come from. This is the case
    it left: a repository adopted at an older version has a local set that
    enumerates eight skills, the kernel now ships nine, and the ninth is not
    in the list being copied. Sourcing from the kernel does not help when the
    kernel's own skill is never looked at - so the repository stays one skill
    short of the kernel for as long as it keeps a local copy."""
    local = project.root / skills.SKILLS_DIR
    newest = sorted(p.name for p in skills.PACKAGED_SKILLS.iterdir() if p.is_dir())[-1]
    shutil.rmtree(local / newest)
    assert not (local / newest / "SKILL.md").exists()

    hosts.export(project.root, "forge")

    assert (local / newest / "SKILL.md").is_file(), (
        f"{newest} ships with the kernel and is still missing after an export"
    )


def test_an_unknown_host_is_refused(project):
    with pytest.raises(KeyError):
        hosts.export(project.root, "nonesuch")


def test_claude_host_copies_skills(project):
    outcome, written = hosts.export(project.root, "claude")
    assert outcome == "copied"
    assert any(p.startswith(".claude/skills/") for p in written)
    for skill in skills.load_skills(project.root):
        dest = project.root / ".claude/skills" / skill.name / "SKILL.md"
        assert dest.is_file()


def test_antigravity_host_copies_skills(project):
    outcome, written = hosts.export(project.root, "antigravity")
    assert outcome == "copied"
    assert any(p.startswith(".agent/skills/") for p in written)
    for skill in skills.load_skills(project.root):
        dest = project.root / ".agent/skills" / skill.name / "SKILL.md"
        assert dest.is_file()


def test_antigravity_host_prefers_existing_agents_dir(project):
    (project.root / ".agents").mkdir()
    outcome, written = hosts.export(project.root, "antigravity")
    assert outcome == "copied"
    assert any(p.startswith(".agents/skills/") for p in written)
    for skill in skills.load_skills(project.root):
        dest = project.root / ".agents/skills" / skill.name / "SKILL.md"
        assert dest.is_file()


# @covers REQ-host-antigravity-rules
def test_antigravity_host_writes_rules(project):
    outcome, written = hosts.export(project.root, "antigravity")
    rule_file = project.root / ".agent/rules/forge.md"
    assert rule_file.is_file()
    assert ".agent/rules/forge.md" in written
    text = rule_file.read_text(encoding="utf-8")
    assert "/forge" in text
    assert "Operating Rules" in text
    assert "Adaptive Clarify Gate" in text
    assert "forge evidence" in text


# @covers REQ-host-antigravity-rules
def test_antigravity_host_rules_include_swarm_protocol(project, tmp_path):
    outcome, written = hosts.export(project.root, "antigravity")
    assert outcome == "copied"
    assert ".agent/rules/forge.md" in written
    text = (project.root / ".agent/rules/forge.md").read_text(encoding="utf-8")
    assert "/swarm" in text
    assert "user-triggered" in text
    assert "Single Writer" in text
    assert "share" in text
    assert "@verifier" in text
    assert "G5" in text
    assert "non-visual" in text
    assert "repetitive-pattern" in text
    assert "375x812" in text
    assert "Incidental Findings" in text
    assert "capture-evidence" in text

    # Global Antigravity install exports the exact same rules content.
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    hosts.export_global("antigravity", home=fake_home)
    global_rule = (fake_home / ".gemini/config/rules/forge.md").read_text(encoding="utf-8")
    assert global_rule == text


def test_codex_host_is_alias_for_agents_md(project):
    outcome, written = hosts.export(project.root, "codex")
    assert outcome == "written"
    assert written == ["AGENTS.md"]
    text = (project.root / "AGENTS.md").read_text(encoding="utf-8")
    assert hosts.MARKER_START in text


def test_forge_install_cli(project, capsys):
    rc = main(["install", "--host", "claude", "--repo", str(project.root)])
    assert rc == 0
    captured = capsys.readouterr()
    assert "copied" in captured.out
    assert ".claude/skills" in captured.out
    assert (project.root / ".claude/skills/forge/SKILL.md").is_file()


def test_forge_install_all_hosts_default(project, capsys):
    rc = main(["install", "--repo", str(project.root)])
    assert rc == 0
    captured = capsys.readouterr()
    assert ".claude/skills" in captured.out
    assert ".agent/skills" in captured.out
    assert "AGENTS.md" in captured.out
    assert (project.root / ".claude/skills/forge/SKILL.md").is_file()
    assert (project.root / ".agent/skills/forge/SKILL.md").is_file()
    assert (project.root / "AGENTS.md").is_file()


# @covers REQ-skill-global-install
def test_forge_install_global_and_init_no_skills(repo, tmp_path, capsys):
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    rc = main(["install", "--global", "--home", str(fake_home)])
    assert rc == 0
    captured = capsys.readouterr()
    assert "~/.claude/skills" in captured.out
    assert "~/.gemini/config/skills" in captured.out
    assert "~/.codex/AGENTS.md" in captured.out
    assert (fake_home / ".gemini/config/skills/forge/SKILL.md").is_file()
    assert (fake_home / ".gemini/config/skills/ui-ux/references/principles.md").is_file()
    assert (fake_home / ".gemini/config/skills/ui-ux/scripts/probe.mjs").is_file()
    assert (fake_home / ".gemini/config/rules/forge.md").is_file()
    assert (fake_home / ".claude/skills/forge/SKILL.md").is_file()
    assert (fake_home / ".claude/skills/ui-ux/references/principles.md").is_file()
    assert (fake_home / ".codex/AGENTS.md").is_file()

    # Running a second time is idempotent.
    rc2 = main(["install", "--global", "--home", str(fake_home)])
    assert rc2 == 0
    assert "unchanged" in capsys.readouterr().out

    # `forge init --no-skills` scaffolds the store without copying `.forge/skills/`.
    repo.write("src/app.py", "x = 1\n")
    rc3 = main(["init", "--no-skills", "--repo", str(repo.root)])
    assert rc3 == 0
    assert (repo.root / ".forge/config.yaml").is_file()
    assert not (repo.root / ".forge/skills").exists()
    assert len(skills.load_skills(repo.root)) >= 9


# ---------------------------------------------------------------------------
# Knowing a copy has drifted
# ---------------------------------------------------------------------------

def test_an_unedited_copy_reads_as_a_copy(project):
    skill = next(s for s in skills.load_skills(project.root) if s.name == "forge")
    assert skills.copy_state(project.root, skill) == "copy"


def test_an_edited_copy_reads_as_stale(project):
    local = project.root / skills.SKILLS_DIR / "forge" / "SKILL.md"
    local.write_text(local.read_text(encoding="utf-8") + "\nan edit\n",
                     encoding="utf-8", newline="\n")

    skill = next(s for s in skills.load_skills(project.root) if s.name == "forge")
    assert skills.copy_state(project.root, skill) == "stale"


def test_line_endings_alone_are_not_a_difference(project):
    """Otherwise a project on the other platform has every copied skill
    reported as diverged."""
    local = project.root / skills.SKILLS_DIR / "forge" / "SKILL.md"
    local.write_bytes(local.read_text(encoding="utf-8").replace("\n", "\r\n")
                      .encode("utf-8"))

    skill = next(s for s in skills.load_skills(project.root) if s.name == "forge")
    assert skills.copy_state(project.root, skill) == "copy"


def test_this_repository_owns_its_skills():
    """The one project that ships them has not inherited anything."""
    from pathlib import Path

    skill = next(s for s in skills.load_skills(Path(".")) if s.name == "forge")
    assert skills.copy_state(Path("."), skill) == "own"
