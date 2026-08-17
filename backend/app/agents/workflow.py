import json
import time
from datetime import UTC, datetime

from langgraph.graph import END, START, StateGraph

from app.agents.state import AnalysisState
from app.schemas.domain import (
    ChallengeBatch,
    ChallengeResult,
    EvidenceBatch,
    EvidenceClaim,
    InconsistencyBatch,
    InconsistencyResult,
    MappingBatch,
    MappingResult,
    RecommendationBatch,
    RecommendationResult,
)
from app.services.readiness import calculate_readiness


def _claim(document: dict, kind: str, title: str, organization: str, date: str,
           description: str, confidence: float = .94) -> EvidenceClaim:
    return EvidenceClaim(source_document_id=document["id"], type=kind, title=title,
                         organization=organization, date=date, description=description,
                         source_excerpt=(document.get("text") or description)[:340], confidence=confidence)


async def extract_evidence(state: AnalysisState) -> dict:
    started = time.perf_counter()
    provider = state.get("provider")
    if getattr(provider, "name", "") == "nvidia":
        documents = [{"id": d["id"], "filename": d["filename"], "text": d.get("text", "")[:12000]} for d in state["documents"]]
        result = await provider.structured_complete(
            "You are the AtlasProof Evidence Investigator. Extract only claims explicitly supported by the supplied deterministically extracted text. Every item must retain the exact source_document_id and a verbatim source_excerpt. Do not give legal advice.",
            json.dumps(documents), EvidenceBatch,
        )
        return {"extracted_evidence": result.items, "run_metadata": {"extract_ms": int((time.perf_counter()-started)*1000)}}
    claims = []
    for doc in state["documents"]:
        name = doc["filename"].lower()
        if "resume" in name:
            claims.append(_claim(doc, "critical_role", "AI Infrastructure Engineer", "NimbusScale", "2025-08", "Led reliability architecture for a distributed AI serving platform."))
            claims.append(_claim(doc, "original_contributions", "Adaptive GPU scheduling system", "NimbusScale", "2025", "Designed scheduling work reported to reduce inference cost by 31%.", .88))
        elif "judge_invitation" in name:
            claims.append(_claim(doc, "judging", "Global AI Buildathon judge invitation", "Open Compute Foundation", "2026-04-12", "Selected and invited to evaluate machine-learning infrastructure submissions."))
        elif "completion_certificate" in name:
            claims.append(_claim(doc, "judging", "Completed Global AI Buildathon judging", "Open Compute Foundation", "2026-05-18", "Completed evaluation of 42 submissions across two judging rounds.", .99))
        elif "award" in name:
            claims.append(_claim(doc, "awards", "AI Systems Impact Award", "Distributed Systems Guild", "2025-11-08", "Received a juried award for production AI infrastructure impact."))
        elif "employment" in name:
            claims.append(_claim(doc, "critical_role", "Senior AI Engineer", "NimbusScale", "2025-06", "Employment letter confirms a senior technical role and platform ownership."))
        elif "publication" in name:
            claims.append(_claim(doc, "scholarly_authorship", "Elastic Serving for Heterogeneous Accelerators", "Journal of AI Systems", "2025-02-14", "Co-authored a peer-reviewed article on accelerator scheduling."))
        elif "speaker" in name:
            claims.append(_claim(doc, "comparable", "ScaleML 2025 invited speaker", "ScaleML Conference", "2025-09-21", "Invited talk on resilient inference architecture.", .89))
        else:
            text = doc.get("text", "")
            if text:
                claims.append(_claim(doc, "comparable", doc["filename"].rsplit(".", 1)[0].replace("_", " "), "", "", text[:500], .68))
    return {"extracted_evidence": claims, "run_metadata": {**state.get("run_metadata", {}), "extract_ms": int((time.perf_counter()-started)*1000)}}


async def map_criteria(state: AnalysisState) -> dict:
    started = time.perf_counter()
    provider = state.get("provider")
    if getattr(provider, "name", "") == "nvidia":
        payload = [{"evidence_id": f"pending-{i}", **item.model_dump()} for i, item in enumerate(state["extracted_evidence"])]
        result = await provider.structured_complete(
            "You are the AtlasProof Criteria Mapper. Map only to these controlled ids: awards, membership, published_material, judging, original_contributions, scholarly_authorship, critical_role, high_remuneration, comparable. Return one mapping per evidence item and preserve its pending evidence_id.",
            json.dumps(payload), MappingBatch,
        )
        return {"criteria_mappings": result.items, "run_metadata": {**state.get("run_metadata", {}), "map_ms": int((time.perf_counter()-started)*1000)}}
    mappings = []
    has_completion = any("Completed" in e.title for e in state["extracted_evidence"])
    for index, evidence in enumerate(state["extracted_evidence"]):
        fit = "strong" if evidence.type in {"awards", "scholarly_authorship"} else "moderate"
        missing = []
        reason = f"The source contains a specific, attributable claim relevant to {evidence.type.replace('_', ' ')}."
        if evidence.type == "judging":
            if "invitation" in evidence.title.lower() and not has_completion:
                fit, missing = "moderate", ["Evidence that judging activity actually occurred"]
                reason = "The invitation proves selection, but not completed participation."
            elif has_completion:
                fit, missing = "strong", []
                reason = "Invitation and completion evidence together document selection and actual participation."
        mappings.append(MappingResult(evidence_id=f"pending-{index}", criterion=evidence.type,
                                      fit=fit, confidence=evidence.confidence, reason=reason,
                                      missing_support=missing))
    return {"criteria_mappings": mappings, "run_metadata": {**state.get("run_metadata", {}), "map_ms": int((time.perf_counter()-started)*1000)}}


async def challenge_mappings(state: AnalysisState) -> dict:
    started = time.perf_counter()
    provider = state.get("provider")
    if getattr(provider, "name", "") == "nvidia":
        payload = [{"mapping_id": f"pending-{i}", **item.model_dump()} for i, item in enumerate(state["criteria_mappings"])]
        result = await provider.structured_complete(
            "You are the AtlasProof Skeptical Adjudicator. Identify evidence-quality objections without predicting an outcome. Invitations are not completion proof. Preserve pending mapping_id. Return only meaningful challenges.",
            json.dumps(payload), ChallengeBatch,
        )
        return {"challenges": result.items}
    challenges = []
    has_completion = any("Completed" in e.title for e in state["extracted_evidence"])
    for index, mapping in enumerate(state["criteria_mappings"]):
        if mapping.criterion == "judging":
            challenges.append(ChallengeResult(mapping_id=f"pending-{index}", severity="low" if has_completion else "high",
                challenge="Completion is now independently documented; retain organizer provenance." if has_completion else "The invitation establishes selection but does not prove that judging occurred.",
                missing_evidence=[] if has_completion else ["Organizer confirmation", "Judging certificate", "Public judging page"], confidence=.96, resolved=has_completion))
        elif mapping.criterion == "original_contributions":
            challenges.append(ChallengeResult(mapping_id=f"pending-{index}", severity="medium", challenge="The impact metric is internally reported and would benefit from independent validation.", missing_evidence=["Independent adoption evidence", "External expert letter"], confidence=.86))
    _ = started
    return {"challenges": challenges}


async def consistency_check(state: AnalysisState) -> dict:
    started = time.perf_counter()
    provider = state.get("provider")
    if getattr(provider, "name", "") == "nvidia":
        result = await provider.structured_complete(
            "You are the AtlasProof Consistency Auditor. Compare dates, titles, employers, organizations, names and quantities. Describe differences only as potential inconsistencies requiring review. Reference pending evidence ids by list position.",
            json.dumps([{"id": f"pending-{i}", **item.model_dump()} for i, item in enumerate(state["extracted_evidence"])]), InconsistencyBatch,
        )
        return {"inconsistencies": result.items}
    evidence = state["extracted_evidence"]
    critical = [e for e in evidence if e.type == "critical_role"]
    issues = []
    if len(critical) > 1:
        issues = [
            InconsistencyResult(kind="role_title", severity="medium", description="Potential inconsistency requiring review: resume lists AI Infrastructure Engineer while the employment letter lists Senior AI Engineer.", evidence_ids=["pending-0", "pending-1"]),
            InconsistencyResult(kind="employment_date", severity="low", description="Potential inconsistency requiring review: employment start appears as June 2025 in one source and August 2025 in another.", evidence_ids=["pending-0", "pending-1"]),
        ]
    _ = started
    return {"inconsistencies": issues}


async def generate_strategy(state: AnalysisState) -> dict:
    started = time.perf_counter()
    provider = state.get("provider")
    if getattr(provider, "name", "") == "nvidia":
        payload = {"evidence": [e.model_dump() for e in state["extracted_evidence"]], "mappings": [m.model_dump() for m in state["criteria_mappings"]], "challenges": [c.model_dump() for c in state["challenges"]], "inconsistencies": [i.model_dump() for i in state["inconsistencies"]]}
        result = await provider.structured_complete(
            "You are the AtlasProof Strategy Agent. Rank concrete next evidence actions by impact divided by effort. Do not offer legal advice or predict immigration outcomes.",
            json.dumps(payload), RecommendationBatch,
        )
        return {"recommendations": sorted(result.items, key=lambda item: item.rank), "run_metadata": {**state.get("run_metadata", {}), "strategy_ms": int((time.perf_counter()-started)*1000)}}
    judging = [e for e in state["extracted_evidence"] if e.type == "judging"]
    has_completion = any("Completed" in e.title for e in judging)
    recommendations = []
    if not has_completion and judging:
        recommendations.append(RecommendationResult(title="Obtain proof judging occurred", reason="The invitation demonstrates selection but not completed judging activity.", impact="high", effort="low", related_criterion="judging", related_evidence_ids=["pending"], suggested_documents=["Judging certificate", "Organizer confirmation", "Public event page"], rank=1))
    recommendations.extend([
        RecommendationResult(title="Add independent contribution validation", reason="External evidence would make the reported infrastructure impact easier to verify.", impact="high", effort="medium", related_criterion="original_contributions", related_evidence_ids=["pending"], suggested_documents=["Customer adoption evidence", "Independent expert letter"], rank=2 if not has_completion else 1),
        RecommendationResult(title="Reconcile role title and start date", reason="Align the resume and employment letter or document why the titles and dates differ.", impact="medium", effort="low", related_criterion="critical_role", related_evidence_ids=["pending"], suggested_documents=["HR confirmation", "Updated resume note"], rank=3 if not has_completion else 2),
    ])
    return {"recommendations": recommendations, "run_metadata": {**state.get("run_metadata", {}), "strategy_ms": int((time.perf_counter()-started)*1000)}}


def calculate_score(state: AnalysisState) -> dict:
    return {"score": calculate_readiness(state["criteria_mappings"], state["challenges"], state["inconsistencies"], len(state["extracted_evidence"]))}


def build_analysis_graph():
    graph = StateGraph(AnalysisState)
    graph.add_node("extract_evidence", extract_evidence)
    graph.add_node("map_criteria", map_criteria)
    graph.add_node("challenge", challenge_mappings)
    graph.add_node("consistency_check", consistency_check)
    graph.add_node("generate_strategy", generate_strategy)
    graph.add_node("calculate_readiness", calculate_score)
    graph.add_edge(START, "extract_evidence")
    graph.add_edge("extract_evidence", "map_criteria")
    graph.add_edge("map_criteria", "challenge")
    graph.add_edge("map_criteria", "consistency_check")
    graph.add_edge(["challenge", "consistency_check"], "generate_strategy")
    graph.add_edge("generate_strategy", "calculate_readiness")
    graph.add_edge("calculate_readiness", END)
    return graph.compile()


ANALYSIS_GRAPH = build_analysis_graph()


def iso_now() -> str:
    return datetime.now(UTC).isoformat()
