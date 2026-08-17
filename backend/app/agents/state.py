from typing import Any, TypedDict

from app.schemas.domain import (
    ChallengeResult,
    EvidenceClaim,
    InconsistencyResult,
    MappingResult,
    RecommendationResult,
    ScoreResult,
)


class AnalysisState(TypedDict, total=False):
    case_id: str
    documents: list[dict]
    extracted_evidence: list[EvidenceClaim]
    criteria_mappings: list[MappingResult]
    challenges: list[ChallengeResult]
    inconsistencies: list[InconsistencyResult]
    recommendations: list[RecommendationResult]
    score: ScoreResult
    errors: list[str]
    run_metadata: dict
    provider: Any
