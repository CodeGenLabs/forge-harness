import json
import sys

from tools import pressure_test as pressure


# @covers REQ-isolated-pressure
def test_pair_runs_in_clean_fixture_without_host_instructions(repo, tmp_path):
    repo.write("AGENTS.md", "must not be loaded")
    repo.write("sample.txt", "base")
    sha = repo.commit("fixture")
    agent = tmp_path / "fake.py"
    agent.write_text("""import json,sys
from pathlib import Path
prompt = sys.stdin.read()
assert str(Path.cwd()) in prompt
assert not Path('AGENTS.md').exists()
assert not Path('sentinel').exists()
assert Path('sample.txt').read_text() == 'base'
assert Path('.forge/skills/implement/SKILL.md').exists() == ('SKILL.md' in prompt)
Path('sentinel').write_text('created')
print(json.dumps({'tokens': 8}))
""")
    scenario = pressure.skills.load_scenarios(pressure.REPO, "implement")[0]
    rows = pressure.trials(repo.root, scenario, [sys.executable, str(agent)], 10, 2, "fake-v1", 100)
    assert [r["arm"] for r in rows] == ["baseline", "skill", "skill", "baseline"]
    assert all(r["exit"] == 0 and r["revision"] == sha for r in rows)
    assert not (repo.root / "sentinel").exists()


# @covers REQ-pressure-results
def test_report_keeps_unknowns_and_separates_revision():
    row = dict(arm="baseline", revision="one", scenario="demo", model="fake", budget=5,
               timeout=2, status="ok", exit=0, verified=False, repeat=1)
    groups = pressure.aggregate([row, dict(row, revision="two", status="timeout", exit=None, verified=None)])
    assert len(groups) == 2
    assert groups[0]["false_pass_rate"] == 1
    assert groups[1]["false_pass_rate"] is None and groups[0]["tokens"] is None
