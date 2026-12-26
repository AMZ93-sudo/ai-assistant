from fastapi.testclient import TestClient
import main
from ai_store import Alarm_Answer,get_alarm_answer_valid

client = TestClient(main.app)

def test_get_health():
    r=client.get("/health")

    assert r.status_code == 200

def test_response_ask(monkeypatch):
    monkeypatch.setattr(main.ai_store,"get_alarm_answer_valid",lambda e: Alarm_Answer(alarm=True,reason="too hot"))
                        
    r=client.post("/ask",json={"question":"hello world"})
    assert r.status_code == 200
    assert r.json()=={"reason":"too hot","state":True}


def test_empty_request():
    r=client.post("/ask",json={"question":""})
    assert r.status_code == 422

def test_ask_docs(monkeypatch):
    # Fake the whole RAG pipeline so the test needs no model, no Chroma and no Gemini call.
    monkeypatch.setattr(main.rag_answer,"answer_with_rag",lambda p : "FAKE")
    r=client.post("/ask_doc",json={"question":"Hello fake"})

    assert r.status_code == 200
    assert r.json() == {"answer":"FAKE"}
    