from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Case,
    Challenge,
    Document,
    EvidenceCriterionMapping,
    EvidenceItem,
    Recommendation,
)
from app.services.analysis import latest_run


def build_graph(db: Session, case: Case) -> dict:
    run = latest_run(db, case.id)
    nodes = [{"id": f"case:{case.id}", "type": "applicant", "label": case.name, "subtitle": case.profession}]
    edges = []
    docs = db.scalars(select(Document).where(Document.case_id == case.id)).all()
    for doc in docs:
        nodes.append({"id": f"doc:{doc.id}", "type": "document", "label": doc.filename, "subtitle": "Source document"})
    if not run:
        return {"nodes": nodes, "edges": edges}
    evidence = db.scalars(select(EvidenceItem).where(EvidenceItem.run_id == run.id)).all()
    mappings = db.scalars(select(EvidenceCriterionMapping).where(EvidenceCriterionMapping.run_id == run.id)).all()
    challenges = db.scalars(select(Challenge).where(Challenge.run_id == run.id)).all()
    recommendations = db.scalars(select(Recommendation).where(Recommendation.run_id == run.id)).all()
    criterion_ids = set()
    mapping_by_evidence = {m.evidence_id: m for m in mappings}
    challenge_by_mapping = {c.mapping_id: c for c in challenges}
    for item in evidence:
        mapping = mapping_by_evidence.get(item.id)
        challenge = challenge_by_mapping.get(mapping.id) if mapping else None
        nodes.append({"id": f"evidence:{item.id}", "type": "evidence", "label": item.title, "subtitle": mapping.fit.title() if mapping else "Unmapped", "data": {"source": next((d.filename for d in docs if d.id == item.source_document_id), ""), "excerpt": item.source_excerpt, "criterion": mapping.criterion if mapping else None, "reason": mapping.reason if mapping else None, "challenge": challenge.challenge if challenge else None, "confidence": item.confidence, "gaps": challenge.missing_evidence if challenge else []}})
        edges.extend([{"source": f"case:{case.id}", "target": f"evidence:{item.id}"}, {"source": f"evidence:{item.id}", "target": f"doc:{item.source_document_id}"}])
        if mapping:
            cid = f"criterion:{mapping.criterion}"
            if cid not in criterion_ids:
                criterion_ids.add(cid); nodes.append({"id": cid, "type": "criterion", "label": mapping.criterion.replace("_", " ").title(), "subtitle": "O-1A evidence category"})
            edges.append({"source": f"evidence:{item.id}", "target": cid})
            if challenge and not challenge.resolved:
                gid = f"gap:{challenge.id}"; nodes.append({"id": gid, "type": "gap", "label": challenge.missing_evidence[0] if challenge.missing_evidence else "Evidence quality gap", "subtitle": "AI-generated challenge"}); edges.append({"source": cid, "target": gid})
    for rec in recommendations[:3]:
        rid = f"recommendation:{rec.id}"; nodes.append({"id": rid, "type": "recommendation", "label": rec.title, "subtitle": f"{rec.impact.title()} impact · {rec.effort.title()} effort"})
        target = f"criterion:{rec.related_criterion}"
        if target in criterion_ids: edges.append({"source": target, "target": rid})
    return {"nodes": nodes, "edges": edges}
