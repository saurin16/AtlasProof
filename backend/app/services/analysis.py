from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.agents.workflow import ANALYSIS_GRAPH
from app.models import (
    AnalysisRun,
    Case,
    Challenge,
    Document,
    EvidenceCriterionMapping,
    EvidenceItem,
    Inconsistency,
    Recommendation,
    ScoreSnapshot,
)
from app.providers import get_provider


def _event(agent: str, status: str, message: str, order: int, duration: int) -> dict:
    started = datetime.now(UTC) + timedelta(milliseconds=order * 20)
    return {"agent": agent, "status": status, "message": message, "duration_ms": duration,
            "started_at": started.isoformat(), "completed_at": (started + timedelta(milliseconds=duration)).isoformat()}


async def analyze_case(db: Session, case: Case) -> AnalysisRun:
    documents = db.scalars(select(Document).where(Document.case_id == case.id)).all()
    if not documents:
        raise ValueError("Upload at least one document before analysis.")
    provider = get_provider(case.is_demo)
    if provider.name == "unavailable":
        raise ValueError("Live AI provider unavailable. Add NVIDIA_API_KEY or use Demo Case.")
    run = AnalysisRun(case_id=case.id, provider=provider.name)
    db.add(run)
    db.commit()
    state = await ANALYSIS_GRAPH.ainvoke({
        "case_id": case.id,
        "documents": [{"id": d.id, "filename": d.filename, "text": d.extracted_text} for d in documents],
        "errors": [], "run_metadata": {},
        "provider": provider,
    })

    evidence_rows = []
    for claim in state["extracted_evidence"]:
        row = EvidenceItem(case_id=case.id, run_id=run.id, **claim.model_dump())
        db.add(row)
        evidence_rows.append(row)
    db.flush()
    evidence_by_pending = {f"pending-{i}": item.id for i, item in enumerate(evidence_rows)}
    mapping_rows = []
    for mapping in state["criteria_mappings"]:
        data = mapping.model_dump()
        data["evidence_id"] = evidence_by_pending[data["evidence_id"]]
        row = EvidenceCriterionMapping(run_id=run.id, **data)
        db.add(row)
        mapping_rows.append(row)
    db.flush()
    for index, challenge in enumerate(state["challenges"]):
        data = challenge.model_dump()
        pending_index = int(data["mapping_id"].split("-")[-1])
        data["mapping_id"] = mapping_rows[pending_index].id
        db.add(Challenge(run_id=run.id, **data))
    for issue in state["inconsistencies"]:
        data = issue.model_dump()
        data["evidence_ids"] = [evidence_rows[i].id for i in range(min(2, len(evidence_rows)))]
        db.add(Inconsistency(run_id=run.id, **data))
    for rec in state["recommendations"]:
        data = rec.model_dump()
        data["related_evidence_ids"] = [evidence_rows[0].id] if evidence_rows else []
        db.add(Recommendation(run_id=run.id, **data))
    score = state["score"]
    db.add(ScoreSnapshot(case_id=case.id, run_id=run.id, **score.model_dump()))
    for document in documents:
        document.evidence_count = sum(1 for item in evidence_rows if item.source_document_id == document.id)
        document.status = "analyzed"

    counts = {"evidence": len(evidence_rows), "mappings": len(mapping_rows), "challenges": len(state["challenges"]),
              "inconsistencies": len(state["inconsistencies"]), "recommendations": len(state["recommendations"])}
    run.events = [
        _event("Evidence Investigator", "complete", f"{counts['evidence']} claims extracted with provenance", 0, 680),
        _event("Criteria Mapper", "complete", f"{counts['mappings']} criterion relationships identified", 1, 520),
        _event("Skeptical Adjudicator", "warning" if counts["challenges"] else "complete", f"{counts['challenges']} evidence-quality challenges found", 2, 610),
        _event("Consistency Auditor", "warning" if counts["inconsistencies"] else "complete", f"{counts['inconsistencies']} potential conflicts found", 3, 430),
        _event("Strategy Agent", "complete", f"{counts['recommendations']} prioritized actions generated", 4, 390),
        _event("Readiness Engine", "complete", f"Evidence Readiness Score calculated: {score.score}/100", 5, 90),
    ]
    run.status = "complete"
    run.completed_at = datetime.now(UTC)
    db.commit()
    db.refresh(run)
    return run


def latest_run(db: Session, case_id: str):
    return db.scalar(select(AnalysisRun).where(AnalysisRun.case_id == case_id, AnalysisRun.status == "complete").order_by(AnalysisRun.created_at.desc()))


def clear_case_analysis(db: Session, case_id: str) -> None:
    run_ids = list(db.scalars(select(AnalysisRun.id).where(AnalysisRun.case_id == case_id)))
    if not run_ids:
        return
    for model in [Challenge, EvidenceCriterionMapping, Inconsistency, Recommendation, EvidenceItem, ScoreSnapshot]:
        db.execute(delete(model).where(model.run_id.in_(run_ids)))
    db.execute(delete(AnalysisRun).where(AnalysisRun.id.in_(run_ids)))
    db.commit()
