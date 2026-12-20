"""Join declared coverage to executions and current, scoped reviews."""
from . import derive, gitio, policy, reviews, taskstate, tdd, walkthrough


def approved(entry):
    return entry.get("valid") and entry.get("verdict") == "approve" and bool(entry.get("evidence"))


def matrix(item):
    scope = item.meta.get("quality_requirements", [])
    if not isinstance(scope, list) or any(not isinstance(x, str) for x in scope):
        raise ValueError("quality_requirements must be a list of requirement IDs")
    cases = walkthrough.extract_cases(item.repo, item)
    tasks = taskstate.list_tasks(item)
    runs = {(r["req"], r["task"], r["node"]): r for r in tdd.records(item)}
    decisions = reviews.summary(item)
    links = derive.build_tests(item.repo)["covers_index"] if gitio.has_commits(item.repo) else {}
    branch_required = policy.evaluate(item)["profile"] == "critical"
    rows = []
    for req in sorted({c.requirement for c in cases if c.requirement.startswith("REQ-")} | set(scope)):
        scenarios = [c.to_dict() for c in cases if c.requirement == req]
        numbers = [t["number"] for t in tasks if req in t["requirements"]]
        tests = []
        for node in sorted(set(links.get(req, []))):
            matches = [runs[req, n, node] for n in numbers if (req, n, node) in runs]
            if not matches:
                tests.append(dict(node=node, status="not_run", valid=False))
            for run in matches:
                tests.append({k: run.get(k) for k in ("node", "task", "phase", "status", "valid", "reason")})
        checks = {k: decisions[k].get(req, {}) for k in ("spec", "technical")}
        executed = bool(tests) and all(t["valid"] and t["status"] == "pass" and
                                       t["phase"] == "green" for t in tests)
        verified = bool(scenarios and numbers and executed and all(map(approved, checks.values()))
                        and (not branch_required or approved(decisions["branch"])))
        rows.append(dict(req=req, scenarios=scenarios, tasks=numbers, tests=tests,
                         linked=bool(tests), executed=executed, verified=verified,
                         evidence={k: v.get("evidence", []) for k, v in checks.items()},
                         reviews=checks, required=req in scope))
    return dict(change=item.name, rows=rows, branch_required=branch_required,
                branch=decisions["branch"], escalated=decisions["escalated"],
                blockers=[r["req"] for r in rows if r["required"] and not r["verified"]])


def blockers(item):
    if "quality_requirements" not in item.meta:
        return []
    try:
        return matrix(item)["blockers"]
    except (ValueError, OSError, gitio.GitError) as exc:
        return [str(exc)]
