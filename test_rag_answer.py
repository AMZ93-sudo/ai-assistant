from rag_answer import build_context, build_prompt, has_good_chunks
from ai_store import get_llm_response
import rag_answer  # needed so monkeypatch can patch names INSIDE rag_answer

def test_build_context ():
    chunks = [
    {"source": "a.txt", "chunk_id": 1, "score": 0.5, "text": "hello"},
    {"source": "b.txt", "chunk_id": 0, "score": 0.4, "text": "world"},]

    assert build_context(chunks) == "[a.txt,1] hello\n[b.txt,0] world"

def test_build_prompt():
    p=build_prompt("Q?","[a.txt,1] hello")
    assert "[a.txt,1] hello" in p
    assert "Q?" in p
    assert "ONLY" in p

def test_has_good_chunks():
    assert has_good_chunks([]) is False
    assert has_good_chunks([{"score":0.05}]) is False
    assert has_good_chunks([{"score":0.70}]) is True

def test_answer_idk_skips_llm(monkeypatch):
    # Low score -> must answer "I don't know" WITHOUT calling the LLM.
    # 1/0 inside the lambda is a booby trap: it crashes the test if the LLM is called.
    # We patch rag_answer.<name> (where it is USED), not ai_store (where it was defined).
    monkeypatch.setattr(rag_answer,"retrieve_chroma",lambda p,k=3: [{'score':0.03}])
    monkeypatch.setattr(rag_answer,"get_llm_response",lambda p :1/0)
    assert rag_answer.answer_with_rag("pizza?") == "I don't know"

def test_answer_good_calls_llm(monkeypatch):
    # Good score -> the LLM (faked here) is called and its text is returned as-is.
    chunk = {"source": "a.txt", "chunk_id": 1, "score": 0.7, "text": "hello"}
    monkeypatch.setattr(rag_answer, "retrieve_chroma", lambda q, k=3: [chunk])
    monkeypatch.setattr(rag_answer, "get_llm_response", lambda p: "FAKE")
    assert rag_answer.answer_with_rag("hi?") == "FAKE"