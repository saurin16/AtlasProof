from collections import Counter, defaultdict

from app.schemas.domain import ChallengeResult, InconsistencyResult, MappingResult, ScoreResult

CATEGORIES = ["awards", "membership", "published_material", "judging", "original_contributions",
              "scholarly_authorship", "critical_role", "high_remuneration", "comparable"]
FIT_POINTS = {"strong": 15, "moderate": 10, "weak": 5, "insufficient": 1}


def calculate_readiness(mappings: list[MappingResult], challenges: list[ChallengeResult],
                        inconsistencies: list[InconsistencyResult], evidence_count: int) -> ScoreResult:
    """Deterministic, evidence-quality score. It is not an approval probability."""
    best: dict[str, int] = defaultdict(int)
    fit_counts = Counter()
    for mapping in mappings:
        points = FIT_POINTS[mapping.fit]
        best[mapping.criterion] = max(best[mapping.criterion], points)
        fit_counts[mapping.fit] += 1

    coverage = min(25, len([v for v in best.values() if v >= 5]) * 4)
    strength = min(20, sum(best.values()) * 20 // 90)
    provenance = min(10, evidence_count)
    diversity = min(10, len(best) * 2)
    gap_penalty = sum({"high": 5, "medium": 3, "low": 1}[c.severity] for c in challenges if not c.resolved)
    inconsistency_penalty = sum({"high": 5, "medium": 3, "low": 1}[i.severity] for i in inconsistencies)
    base = 5
    score = max(0, min(100, base + coverage + strength + provenance + diversity - gap_penalty - inconsistency_penalty))

    breakdown = [
        {"value": base, "label": "Baseline evidence organization", "kind": "positive"},
        {"value": coverage, "label": f"Coverage across {len(best)} evidence categories", "kind": "positive"},
        {"value": strength, "label": f"Mapping strength ({fit_counts['strong']} strong, {fit_counts['moderate']} moderate)", "kind": "positive"},
        {"value": provenance, "label": "Source-linked evidence completeness", "kind": "positive"},
        {"value": diversity, "label": "Evidence diversity", "kind": "positive"},
        {"value": -gap_penalty, "label": "Unresolved evidence-quality gaps", "kind": "negative"},
        {"value": -inconsistency_penalty, "label": "Potential inconsistencies requiring review", "kind": "negative"},
    ]
    category_scores = {category: min(100, round(best.get(category, 0) / 15 * 100)) for category in CATEGORIES}
    return ScoreResult(score=score, breakdown=breakdown, category_scores=category_scores)
