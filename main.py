from fastapi import FastAPI,HTTPException
from prediction import predict_alarm
from sensor_monitor import classify_distance
from pydantic import BaseModel,Field

# Open the restaurant
app = FastAPI()

class AskRequest(BaseModel):
    question:str = Field(min_length=1)

class AskResponse(BaseModel):
    answer:str = Field(min_length=1)


@app.get("/health")
def get_health():
    return {"status":"Ok"}

@app.get("/classify/{distance}")
def classify(distance:int):
    return {"classification":classify_distance(distance)}

@app.get("/alarm_check/{distance}")
def alarm_check(distance:int,threshold:int):
    if distance < 1:
        raise  HTTPException (status_code=444,detail="distance is not valid")
    else:

        return {"distance":distance ,
            "threshold":threshold,
            "alarm_state":predict_alarm(distance,threshold)}


@app.post("/ask",response_model= AskResponse)
def response_ask(req:AskRequest):
    return {"answer":f"you asked: {req.question}"}



