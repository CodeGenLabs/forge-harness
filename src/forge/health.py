"""Read-only health view of committed anchors and drift decisions."""
from collections import Counter
from pathlib import Path

from . import anchor, ledger, store


def report(repo: Path) -> dict:
    entries = ledger.load_ledger(repo)
    pending = {entry.id for entry in ledger.open_entries(repo)}
    candidates = {c.id for c in store.load_store(repo) if c.is_candidate}
    rows = []
    claim_counts, anchor_counts = Counter(), Counter()
    for drift in anchor.classify_store(repo):
        row = drift.to_dict()
        status = row["status"] or "unclassified"
        if drift.errors and not any(r.changed for r in drift.results):
            status = "unclassified"
        claim_counts[status] += 1
        anchor_counts.update(result.status.value for result in drift.results)
        if drift.errors:
            anchor_counts["unclassified"] += len(drift.errors)
        history = [{"id": e.id, "status": e.status, "verdict": e.verdict}
                   for e in entries if e.claim == drift.claim_id]
        opened = [entry["id"] for entry in history if entry["id"] in pending]
        row.update(status=status, candidate=drift.claim_id in candidates, ledger=history,
                   open_entries=opened, needs_attention=drift.obligating and bool(drift.changed or opened),
                   inspect=f"forge trace {drift.claim_id}")
        rows.append(row)
    order = ("missing", "stale", "unclassified", "shifted", "fresh")
    rows.sort(key=lambda r: (not r["needs_attention"], not r["obligating"],
                             order.index(r["status"]), r["claim"]))
    return dict(claims=len(rows), anchors=sum(anchor_counts.values()),
                claim_counts=dict(claim_counts), anchor_counts=dict(anchor_counts),
                priority=[r["claim"] for r in rows if r["needs_attention"]], rows=rows)
