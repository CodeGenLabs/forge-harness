"""Read-only task routing. Artifact order and gate decisions belong to the kernel."""
from . import change, gates, policy, schema, taskstate, walkthrough


def selection(repo, reference):
    if reference:
        return change.find_change(repo, reference), None
    choices = [c for c in change.list_changes(repo)
               if any(p.is_file() for p in c.root.rglob("*"))]
    if len(choices) == 1:
        return choices[0], None
    return None, dict(change=None, phase="understand", task=None, skill="forge",
                      action="select_change" if choices else "create_change",
                      blockers=[c.name for c in choices])


def recommend(item):
    rules = policy.evaluate(item)

    def result(action, phase, skill, blockers=(), task=None):
        return dict(change=item.name, phase=phase, task=task, skill=skill, action=action,
                    blockers=list(blockers), policy=rules)

    if rules["blockers"]:
        return result("upgrade_track", "understand", "forge", rules["blockers"])
    if item.track == "A":
        return result("investigate", "investigate", "investigate")

    states = item.state(schema.load_schema(item.repo, item.workflow))
    for artifact in states:
        name = artifact.id
        if name in ("verification", "evidence"):
            continue
        skill = "plan-tasks" if name == "tasks" else "specify"
        phase = "tasks" if name == "tasks" else "spec"
        if artifact.state == change.MISSING:
            return result("write_" + name, phase, skill, [artifact.reason] if artifact.reason else [])
        if artifact.state == change.COMPLETE and name in ("spec", "impact", "tasks"):
            point = "analyze:post" if name == "tasks" else name + ":post"
            errors = [issue.message for gate in gates.run_gate(item.repo, point, item)
                      if gate.blocks for issue in gate.errors]
            if errors:
                return result("repair_" + name, phase, skill, errors)

    checkpoint = taskstate.recovery(item)
    if not checkpoint["valid"]:
        action = "rerun_tests" if checkpoint["action"] == "rerun tests" else "inspect_checkpoint"
        return result(action, "implement", "implement", [checkpoint["action"]], checkpoint["task"])
    tasks = taskstate.list_tasks(item)
    if not tasks and any(s.id == "tasks" and s.state == change.COMPLETE for s in states):
        return result("write_tasks", "tasks", "plan-tasks", ["no task checkboxes"])
    pending = [t for t in tasks if t["state"] != "done"]
    if pending:
        task = next((t for t in pending if t["state"] != "ready"), pending[0])
        stage = task["stage"]
        action = {"blocked": "wait", "red": "fix_test", "review": "review_task",
                  "ready": "start_task"}.get(stage, "implement")
        return result(action, "implement", "implement",
                      ["blocked task"] if action == "wait" else [], task["number"])

    if any(s.id == "evidence" and s.state == change.MISSING for s in states):
        return result("capture_evidence", "verify", "capture-evidence")
    if any(s.id == "evidence" and s.state == change.COMPLETE for s in states):
        errors = [i.message for i in walkthrough.check_evidence(item.repo, item) if i.level == "ERROR"]
        if errors:
            return result("capture_evidence", "verify", "capture-evidence", errors)
    errors = [i.message for result_gate in gates.run_gate(item.repo, "verify:post", item)
              if result_gate.blocks for i in result_gate.errors]
    if not errors:
        errors = [i.message for i in gates.verification_issues(item.repo, item)]
    if errors:
        return result("verify", "verify", "forge", errors)
    return result("await_approval", "sync", "curate-knowledge", ["G5 human approval"])
