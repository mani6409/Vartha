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


def _chat(client, message, conversation_id=None):
    body = {"message": message, "language": "en"}
    if conversation_id:
        body["conversation_id"] = conversation_id
    response = client.post("/api/chat", json=body)
    assert response.status_code == 200
    return response.json()


def test_scheme_name_beats_common_words():
    with TestClient(app) as client:
        assert "Kisan Credit Card" in _chat(client, "Tell me about Kisan Credit Card")["reply"]


def test_hyphen_variants_match():
    # The catalogue writes e‑NAM / PM‑KISAN with a non-breaking hyphen.
    with TestClient(app) as client:
        for message in ["tell me about e-NAM", "tell me about enam"]:
            assert "e‑NAM" in _chat(client, message)["reply"]
        assert "PM‑KISAN" in _chat(client, "pm-kisan")["reply"]


def test_followup_naming_new_scheme_switches():
    with TestClient(app) as client:
        _chat(client, "Tell me about Kisan Credit Card", "switch-test")
        reply = _chat(client, "documents needed for Fasal Bima Yojana", "switch-test")["reply"]
        assert "Fasal Bima" in reply and "Kisan Credit Card" not in reply


def test_no_conversation_id_does_not_share_context():
    with TestClient(app) as client:
        _chat(client, "Tell me about Kisan Credit Card")
        reply = _chat(client, "What documents are required?")["reply"]
        assert "Kisan Credit Card" not in reply
