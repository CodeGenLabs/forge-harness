import pytest

from forge import hosts
from forge.cli import main


# @covers REQ-phase-one
def test_phase_one_pointer_and_guard_cli_surfaces_coexist(tmp_path, capsys):
    hosts.export(tmp_path, "agents-md")
    instructions = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "`forge skill show <name>`" in instructions
    assert main(["skill", "show", "forge", "--repo", str(tmp_path)]) == 0
    assert "name: forge" in capsys.readouterr().out

    with pytest.raises(SystemExit) as result:
        main(["guard", "--help"])
    assert result.value.code == 0
    help_text = capsys.readouterr().out
    for option in ("--paths", "--change", "--task"):
        assert option in help_text
