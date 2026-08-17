def test_demo_journey_improves_score_and_resolves_judging_gap(client):
    case = client.post("/api/demo").json(); case_id = case["id"]
    before = client.get(f"/api/cases/{case_id}/analysis/latest").json()
    evidence_before = client.get(f"/api/cases/{case_id}/evidence").json()
    judging_before = next(e for e in evidence_before if "invitation" in e["title"].lower())
    assert judging_before["challenge"]["resolved"] is False
    assert client.get(f"/api/cases/{case_id}/graph").json()["nodes"]
    assert client.get(f"/api/cases/{case_id}/recommendations").json()[0]["related_criterion"] == "judging"
    response = client.post(f"/api/cases/{case_id}/demo-completion")
    assert response.status_code == 200
    after = client.get(f"/api/cases/{case_id}/analysis/latest").json()
    assert after["score"] > before["score"]
    assert after["previous_score"] == before["score"]
    evidence_after = client.get(f"/api/cases/{case_id}/evidence").json()
    assert all(e.get("challenge") is None or e["challenge"]["resolved"] for e in evidence_after if e["type"] == "judging")


def test_manual_text_upload_analysis(client):
    case = client.post("/api/cases", json={"name":"Rina Shah","profession":"Researcher"}).json()
    upload = client.post(f"/api/cases/{case['id']}/documents", files={"file":("notes.txt", b"Invited conference speaker and project lead.", "text/plain")})
    assert upload.status_code == 201
    assert client.post(f"/api/cases/{case['id']}/analyze").status_code == 200
    assert client.get(f"/api/cases/{case['id']}/evidence").json()[0]["source"] == "notes.txt"

