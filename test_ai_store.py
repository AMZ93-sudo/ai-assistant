#fake test without real Gemini Call 
import ai_store
import pytest
from pydantic import ValidationError
from google.genai._interactions_errors import APIStatusError
import json


@pytest.fixture (autouse=True) # to work for every test
def guard(monkeypatch):
    def boom(question:str):
        raise RuntimeError("Calling real Gemini Call")
    monkeypatch.setattr(ai_store,"get_llm_response",boom)


class fake503(APIStatusError):
    def __init__(self):
        self.status_code= 503

def test_get_llm_response(monkeypatch):
    fake_text = '{"alarm": true, "reason": "too hot"}' #fake text that fake the return Json/Dict
    monkeypatch.setattr(ai_store,"get_llm_response",lambda prompt: fake_text)

    result = ai_store.get_alarm_answer("any question text (fake)")
    assert result.alarm is True
    assert result.reason == "too hot"

def test_get_alarm_answer_bad_json(monkeypatch):

    fake_text = ' {" is_sensor": 1 }'
    monkeypatch.setattr(ai_store,"get_llm_response",lambda prompt:fake_text)
    with pytest.raises(ValidationError):
        result=ai_store.get_alarm_answer("any fake question")

def test_get_alarm_answer_with_fences(monkeypatch):
    fake_text = "```json\n{\"alarm\": false, \"reason\": \"normal\"}\n```\n"
    monkeypatch.setattr(ai_store,"get_llm_response",lambda prompt: fake_text)
    result= ai_store.get_alarm_answer("any question fake")

    assert result.alarm is False
    assert result.reason == "normal"

def test_retry_works_first_time(monkeypatch):
    fake_answer=ai_store.Alarm_Answer(alarm=True,reason="too hot")
    monkeypatch.setattr(ai_store,"get_alarm_answer",lambda question:fake_answer)
    result=ai_store.get_alarm_answer_with_retry("Any fake question")

    assert result.alarm is True

def test_fake503():
    err=fake503()
    assert err.status_code ==503
    assert isinstance(err,APIStatusError)

def test_test_retry_fails_twice_then_works(monkeypatch):
    call=[] # empty list
    fake_answer= ai_store.Alarm_Answer(alarm=True,reason="too hot")
    def fake_get(question):
        call.append(1)
        if len(call) < 3:
            raise fake503()
        return fake_answer
    monkeypatch.setattr(ai_store,"get_alarm_answer",fake_get)
    monkeypatch.setattr(ai_store.time,"sleep",lambda s:None)
    result=ai_store.get_alarm_answer_with_retry("Any fake question")
    assert result.alarm is True
    assert len(call) == 3

def test_retry_gives_up_after_three(monkeypatch):
    calls=[]
    def fake_get(question):
        calls.append(1)
        raise fake503()

    monkeypatch.setattr(ai_store,"get_alarm_answer",fake_get)
    monkeypatch.setattr(ai_store.time,"sleep",lambda S:None)

    with pytest.raises(APIStatusError):
        ai_store.get_alarm_answer_with_retry("Any fake question")

    assert len(calls) == 3

def test_prompt_contains_rules_and_question(monkeypatch):
    seen=[]
    def fake_llm(prompt):
        seen.append(prompt)
        answer = {"alarm":True,"reason":"too hot"}
        return json.dumps(answer)

    monkeypatch.setattr(ai_store,"get_llm_response",fake_llm)
    result = ai_store.get_alarm_answer("Distance is 7cm. Alarm?")

    # d19: prompt/v2 says "bigger than or equal" (v1 said "less than or equal"), so the test now looks for the new words.
    assert "bigger than or equal" in seen[0]
    assert "Distance is 7cm. Alarm?" in seen[0] #check for user question inside prompt

def test_valid_retry_second_ok (monkeypatch):
    calls=[]
    replies = ['not json at all', '{"alarm": true, "reason": "8 cm"}']
    def fake_llm(prompt):
        calls.append(1)
        return replies[len(calls)-1]

    monkeypatch.setattr(ai_store,"get_llm_response",fake_llm)
    result = ai_store.get_alarm_answer_valid("Distance is 8cm. Alarm?")

    assert result.alarm is True
    assert len(calls) == 2

def test_valid_retry_both_bad(monkeypatch):
    calls=[]
    def fake_llm(prompt):
        calls.append(1)
        return "not valid json"
    monkeypatch.setattr(ai_store,"get_llm_response",fake_llm)
    with pytest.raises(ValidationError):
        ai_store.get_alarm_answer_valid("Distance is 8cm. Alarm?")
    assert len(calls) == 2

def test_timeout_is_not_retried(monkeypatch):
    calls=[]
    def fake_llm(question):
        calls.append(1)
        raise TimeoutError
    monkeypatch.setattr(ai_store,"get_llm_response",fake_llm)
    with pytest.raises(TimeoutError):
        ai_store.get_alarm_answer_with_retry("Distance is 8cm. Alarm?")
    assert len(calls) == 1

def test_forgot_to_patch():
    with pytest.raises(RuntimeError):
        ai_store.get_llm_response("hi")             
