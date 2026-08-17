from io import BytesIO

from app.schemas.domain import EvidenceClaim, MappingResult


def test_evidence_schema_requires_provenance():
    claim = EvidenceClaim(source_document_id="doc", type="judging", title="Judge", description="Selected", source_excerpt="Invitation text", confidence=.9)
    assert claim.source_document_id == "doc"


def test_mapping_fit_is_controlled():
    mapping = MappingResult(evidence_id="e", criterion="judging", fit="strong", confidence=.9, reason="Clear")
    assert mapping.fit == "strong"


def test_invalid_upload_is_rejected(client):
    case = client.post("/api/cases", json={"name":"Test","profession":"Engineer"}).json()
    response = client.post(f"/api/cases/{case['id']}/documents", files={"file":("malware.exe", BytesIO(b"MZ"), "application/octet-stream")})
    assert response.status_code == 415
    assert "Unsupported" in response.json()["detail"]

