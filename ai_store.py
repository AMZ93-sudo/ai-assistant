from google import genai
import json
from pydantic import BaseModel,ValidationError
from google.genai._interactions_errors import APIStatusError
import time
from pathlib import Path

MODEL_NAME = "gemini-3.5-flash-lite" #model="gemini-3.5-flash-lite", gemini-4-hydrogen
log_tokens=[]
latency=[]
class Alarm_Answer(BaseModel):
    alarm:bool
    reason:str

def get_llm_response(prompt:str):
    # use genai framework
    client = genai.Client()
    response=client.interactions.create(
        model=MODEL_NAME, 
        input=prompt
    )
    print(f"""
         total of input tokens: {response.usage.total_input_tokens}\n 
         total of output tokens:{response.usage.total_output_tokens}\n 
         total tokens           {response.usage.total_tokens} """)
    log_tokens.append(response.usage.total_tokens)
    return response.output_text # in JSON format

def load_prompt(version:str)->str:
    path= Path("prompt")/f"{version}.txt"
    return path.read_text(encoding="utf-8")

def get_alarm_answer(question:str)->Alarm_Answer:
    prompt = load_prompt("v2")+"\nQ:" +f"{question}"
    start = time.perf_counter() #start the stop watch 
    text = get_llm_response(prompt)
    latency.append (time.perf_counter() - start)
    text=  text.strip() # strip unwanted fillers 
    text = text.removeprefix("```json")
    text = text.removesuffix("```")

    return Alarm_Answer.model_validate_json(text)

def get_alarm_answer_with_retry(question:str)->Alarm_Answer:
     for attempt in range(3):  
        try:
            return get_alarm_answer(question)
        except APIStatusError as e :
            if e.status_code in (429,503):   
                time.sleep((attempt +1 )* 2)
            else:
                raise #bare raise , just return the error as it"s 
            if attempt == 2:
                raise 

def get_alarm_answer_valid(question:str)->Alarm_Answer:
    for attempt in range(2):
        try:
            return get_alarm_answer_with_retry(question)
        except ValidationError as e:
            if attempt == 1:
                raise
