from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    profession: str = Field(default="", max_length=200)


class CaseOut(ORMModel):
    id: str
    name: str
    pathway: str
    profession: str
    is_demo: bool
    created_at: datetime


class DocumentOut(ORMModel):
    id: str
    filename: str
    mime_type: str
    status: str
    evidence_count: int


class EvidenceClaim(BaseModel):
    source_document_id: str
    type: str
    title: str
    organization: str = ""
    date: str = ""
    description: str
    source_excerpt: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)


class MappingResult(BaseModel):
    evidence_id: str
    criterion: str
    fit: Literal["strong", "moderate", "weak", "insufficient"]
    confidence: float = Field(ge=0, le=1)
    reason: str
    missing_support: list[str] = []


class ChallengeResult(BaseModel):
    mapping_id: str
    severity: Literal["low", "medium", "high"]
    challenge: str
    missing_evidence: list[str] = []
    confidence: float = Field(ge=0, le=1)
    resolved: bool = False


class InconsistencyResult(BaseModel):
    kind: str
    severity: Literal["low", "medium", "high"]
    description: str
    evidence_ids: list[str]


class RecommendationResult(BaseModel):
    title: str
    reason: str
    impact: Literal["low", "medium", "high"]
    effort: Literal["low", "medium", "high"]
    related_criterion: str
    related_evidence_ids: list[str]
    suggested_documents: list[str]
    rank: int


class EvidenceBatch(BaseModel):
    items: list[EvidenceClaim]


class MappingBatch(BaseModel):
    items: list[MappingResult]


class ChallengeBatch(BaseModel):
    items: list[ChallengeResult]


class InconsistencyBatch(BaseModel):
    items: list[InconsistencyResult]


class RecommendationBatch(BaseModel):
    items: list[RecommendationResult]


class AgentEvent(BaseModel):
    agent: str
    status: Literal["running", "complete", "warning", "error"]
    message: str
    duration_ms: int | None = None
    started_at: str
    completed_at: str | None = None


class ScoreResult(BaseModel):
    score: int = Field(ge=0, le=100)
    breakdown: list[dict]
    category_scores: dict[str, int]


class AnalysisSummary(BaseModel):
    run_id: str
    status: str
    score: int
    previous_score: int | None
    score_change: int
    evidence_count: int
    criteria_supported: int
    critical_gaps: int
    contradictions: int
    events: list[dict]
    breakdown: list[dict]
    category_scores: dict[str, int]
    provider: str
