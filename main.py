from fastapi import FastAPI,HTTPException
from prediction import predict_alarm
from sensor_monitor import classify_distance
from pydantic import BaseModel,Field,ValidationError
import ai_store
from google.genai._interactions_errors import APIStatusError
import rag_answer  # d18: our RAG pipeline (retrieve + prompt + LLM)

# Open the restaurant
app = FastAPI()

class AskRequest(BaseModel):
    question:str = Field(min_length=1)

class AskResponse(BaseModel):
    reason:str = Field(min_length=1)
    state:bool

class DocResponse(BaseModel):
    answer:str


@app.get("/health")
def get_health():
    return {"status":"Ok"}


@app.get("/alarm_check/{distance}")
def alarm_check(distance:int,threshold:int):
    if distance < 1:
        raise  HTTPException (status_code=444,detail="distance is not valid")
    else:

        return {"distance":distance ,
            "threshold":threshold,
            "alarm_state":predict_alarm(distance,threshold)}


@app.post("/ask", response_model=AskResponse)
def response_ask(req: AskRequest) -> AskResponse:
    try:
        # response = get_alarm_answer_with_retry(req.question)
        response = ai_store.get_alarm_answer_valid(req.question)
    except APIStatusError as e:
        if e.status_code in (429, 503):
            raise HTTPException(status_code=503, detail="AI service is busy, try again later")
        else:
            raise HTTPException(status_code=500, detail="AI request failed")
    except ValidationError:
        raise HTTPException(status_code=502, detail="AI returned an invalid answer")

    return AskResponse(state=response.alarm,reason=response.reason)

# Question about our DOCUMENTS (RAG). /ask is the alarm endpoint; this one returns free text with citations.
@app.post("/ask_doc",response_model=DocResponse)
def ask_docs (req:AskRequest)->DocResponse:
    text= rag_answer.answer_with_rag(req.question)
    return DocResponse(answer=text)




