from app.schemas.domain import ChallengeResult, InconsistencyResult, MappingResult
from app.services.readiness import calculate_readiness


def mapping(criterion="judging", fit="moderate"):
    return MappingResult(evidence_id="e", criterion=criterion, fit=fit, confidence=.9, reason="test")


def test_readiness_is_bounded_and_explainable():
    result = calculate_readiness([mapping("judging", "strong")]*20, [], [], 100)
    assert 0 <= result.score <= 100
    assert result.breakdown
    assert result.category_scores["judging"] == 100


def test_unresolved_challenge_and_inconsistency_reduce_score():
    mappings = [mapping("judging", "moderate"), mapping("awards", "strong")]
    baseline = calculate_readiness(mappings, [], [], 2).score
    challenged = calculate_readiness(mappings, [ChallengeResult(mapping_id="m", severity="high", challenge="missing", confidence=.9)], [InconsistencyResult(kind="title", severity="medium", description="review", evidence_ids=["a","b"])], 2).score
    assert challenged == baseline - 8


def test_completion_quality_improves_score():
    before = calculate_readiness([mapping()], [ChallengeResult(mapping_id="m", severity="high", challenge="invitation only", confidence=.9)], [], 1).score
    after = calculate_readiness([mapping(fit="strong")], [ChallengeResult(mapping_id="m", severity="low", challenge="resolved", confidence=.9, resolved=True)], [], 2).score
    assert after > before

