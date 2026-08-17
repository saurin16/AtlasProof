import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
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
from app.schemas.domain import AnalysisSummary, CaseCreate, CaseOut, DocumentOut
from app.services.analysis import analyze_case, clear_case_analysis, latest_run
from app.services.demo import add_completion_document, get_or_create_demo_case
from app.services.documents import save_upload
from app.services.graph import build_graph

router = APIRouter(prefix="/api")


def case_or_404(db: Session, case_id: str) -> Case:
    case = db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found.")
    return case


@router.get("/health")
def health():
    return {"status": "ok", "service": "atlasproof-api"}


@router.get("/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ready", "demo_mode": get_settings().demo_mode}


@router.post("/cases", response_model=CaseOut, status_code=201)
def create_case(payload: CaseCreate, db: Session = Depends(get_db)):
    case = Case(name=payload.name, profession=payload.profession)
    db.add(case); db.commit(); db.refresh(case)
    return case


@router.get("/cases/{case_id}", response_model=CaseOut)
def get_case(case_id: str, db: Session = Depends(get_db)):
    return case_or_404(db, case_id)


@router.post("/demo", response_model=CaseOut)
async def launch_demo(db: Session = Depends(get_db)):
    case = get_or_create_demo_case(db)
    completion = db.scalar(select(Document).where(Document.case_id == case.id, Document.filename == "Judging_Completion_Certificate.pdf"))
    if completion:
        db.delete(completion); db.commit()
    clear_case_analysis(db, case.id)
    await analyze_case(db, case)
    return case


@router.post("/cases/{case_id}/demo-completion", response_model=DocumentOut)
async def add_demo_completion(case_id: str, db: Session = Depends(get_db)):
    case = case_or_404(db, case_id)
    if not case.is_demo:
        raise HTTPException(400, "Demo evidence is available only for the synthetic Demo Case.")
    doc = add_completion_document(db, case)
    await analyze_case(db, case)
    return doc


@router.post("/cases/{case_id}/documents", response_model=DocumentOut, status_code=201)
async def upload_document(case_id: str, file: UploadFile, db: Session = Depends(get_db)):
    case_or_404(db, case_id)
    filename, storage_name, extracted_text = await save_upload(file, case_id)
    doc = Document(case_id=case_id, filename=filename, storage_name=storage_name,
                   mime_type=file.content_type or "application/octet-stream", extracted_text=extracted_text)
    db.add(doc); db.commit(); db.refresh(doc)
    return doc


@router.get("/cases/{case_id}/documents", response_model=list[DocumentOut])
def list_documents(case_id: str, db: Session = Depends(get_db)):
    case_or_404(db, case_id)
    return db.scalars(select(Document).where(Document.case_id == case_id).order_by(Document.created_at)).all()


@router.post("/cases/{case_id}/analyze")
async def run_analysis(case_id: str, db: Session = Depends(get_db)):
    case = case_or_404(db, case_id)
    active = db.scalar(select(AnalysisRun).where(AnalysisRun.case_id == case_id, AnalysisRun.status == "running"))
    if active:
        raise HTTPException(409, "An analysis is already running for this case.")
    try:
        run = await analyze_case(db, case)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"run_id": run.id, "status": run.status}


def summary_for(db: Session, case_id: str) -> AnalysisSummary:
    run = latest_run(db, case_id)
    if not run:
        raise HTTPException(404, "No completed analysis is available.")
    snapshots = db.scalars(select(ScoreSnapshot).where(ScoreSnapshot.case_id == case_id).order_by(ScoreSnapshot.created_at.desc())).all()
    current = snapshots[0]
    previous = snapshots[1].score if len(snapshots) > 1 else None
    evidence_count = db.scalar(select(func.count()).select_from(EvidenceItem).where(EvidenceItem.run_id == run.id)) or 0
    supported = db.scalar(select(func.count(func.distinct(EvidenceCriterionMapping.criterion))).where(EvidenceCriterionMapping.run_id == run.id, EvidenceCriterionMapping.fit.in_(["strong", "moderate"]))) or 0
    gaps = db.scalar(select(func.count()).select_from(Challenge).where(Challenge.run_id == run.id, Challenge.resolved.is_(False), Challenge.severity.in_(["high", "medium"]))) or 0
    conflicts = db.scalar(select(func.count()).select_from(Inconsistency).where(Inconsistency.run_id == run.id)) or 0
    return AnalysisSummary(run_id=run.id, status=run.status, score=current.score, previous_score=previous,
        score_change=current.score - previous if previous is not None else 0, evidence_count=evidence_count,
        criteria_supported=supported, critical_gaps=gaps, contradictions=conflicts, events=run.events,
        breakdown=current.breakdown, category_scores=current.category_scores, provider=run.provider)


@router.get("/cases/{case_id}/analysis/latest", response_model=AnalysisSummary)
def get_latest_analysis(case_id: str, db: Session = Depends(get_db)):
    case_or_404(db, case_id)
    return summary_for(db, case_id)


@router.get("/cases/{case_id}/analysis/runs")
def get_runs(case_id: str, db: Session = Depends(get_db)):
    case_or_404(db, case_id)
    runs = db.scalars(select(AnalysisRun).where(AnalysisRun.case_id == case_id).order_by(AnalysisRun.created_at.desc())).all()
    return [{"id": r.id, "status": r.status, "provider": r.provider, "events": r.events, "created_at": r.created_at} for r in runs]


@router.get("/cases/{case_id}/evidence")
def get_evidence(case_id: str, db: Session = Depends(get_db)):
    run = latest_run(db, case_id)
    if not run: return []
    evidence = db.scalars(select(EvidenceItem).where(EvidenceItem.run_id == run.id)).all()
    mappings = db.scalars(select(EvidenceCriterionMapping).where(EvidenceCriterionMapping.run_id == run.id)).all()
    challenges = db.scalars(select(Challenge).where(Challenge.run_id == run.id)).all()
    mapping_by_evidence = {m.evidence_id: m for m in mappings}; challenge_by_mapping = {c.mapping_id: c for c in challenges}
    docs = {d.id: d.filename for d in db.scalars(select(Document).where(Document.case_id == case_id))}
    return [{"id": e.id, "title": e.title, "type": e.type, "organization": e.organization, "date": e.date,
             "description": e.description, "source_excerpt": e.source_excerpt, "source": docs.get(e.source_document_id),
             "confidence": e.confidence, "mapping": ({"criterion": m.criterion, "fit": m.fit, "reason": m.reason, "missing_support": m.missing_support} if (m := mapping_by_evidence.get(e.id)) else None),
             "challenge": ({"severity": c.severity, "challenge": c.challenge, "missing_evidence": c.missing_evidence, "resolved": c.resolved} if m and (c := challenge_by_mapping.get(m.id)) else None)} for e in evidence]


@router.get("/cases/{case_id}/recommendations")
def get_recommendations(case_id: str, db: Session = Depends(get_db)):
    run = latest_run(db, case_id)
    if not run: return []
    rows = db.scalars(select(Recommendation).where(Recommendation.run_id == run.id).order_by(Recommendation.rank)).all()
    return [{"id": r.id, "title": r.title, "reason": r.reason, "impact": r.impact, "effort": r.effort, "related_criterion": r.related_criterion, "suggested_documents": r.suggested_documents, "status": r.status} for r in rows]


@router.post("/cases/{case_id}/recommendations/{recommendation_id}/address")
def address_recommendation(case_id: str, recommendation_id: str, db: Session = Depends(get_db)):
    case_or_404(db, case_id)
    rec = db.get(Recommendation, recommendation_id)
    if not rec: raise HTTPException(404, "Recommendation not found.")
    rec.status = "addressed"; db.commit()
    return {"status": "addressed"}


@router.get("/cases/{case_id}/graph")
def get_graph(case_id: str, db: Session = Depends(get_db)):
    return build_graph(db, case_or_404(db, case_id))


@router.get("/criteria")
def criteria():
    path = Path(__file__).resolve().parents[1] / "knowledge" / "o1a_criteria.json"
    return json.loads(path.read_text())

