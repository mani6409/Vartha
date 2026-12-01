from fastapi.testclient import TestClient
from app.main import app

def test_list_schemes():
    with TestClient(app) as client:
        response = client.get("/api/schemes")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) and data
        for field in ["id", "scheme_id", "scheme_name", "description", "official_source_url"]:
            assert field in data[0]

def test_scheme_detail():
    with TestClient(app) as client:
        data = client.get("/api/schemes").json()
        scheme_id = data[0]["id"]
        response = client.get(f"/api/schemes/{scheme_id}")
        assert response.status_code == 200
        assert response.json()["id"] == scheme_id

def test_chat_scheme_search_and_followup():
    with TestClient(app) as client:
        first = client.post("/api/chat", json={
            "message": "Tell me about PM Kisan",
            "language": "en",
            "conversation_id": "test-followup",
        })
        assert first.status_code == 200
        assert "PM" in first.json()["reply"]
        assert first.json()["schemes"]

        second = client.post("/api/chat", json={
            "message": "What documents are required?",
            "language": "en",
            "conversation_id": "test-followup",
        })
        assert second.status_code == 200
        assert second.json()["intent"] == "documents"
        assert second.json()["schemes"]
        assert "documents" in second.json()["reply"].lower()

def test_chat_rejects_blank_message():
    with TestClient(app) as client:
        response = client.post("/api/chat", json={
            "message": "   ", "language": "en", "conversation_id": "blank-test"
        })
        assert response.status_code == 400
