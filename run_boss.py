import ai_store
from ai_store import get_alarm_answer,get_llm_response
import time
questions = [
    {
        "question": "Sensor T-1 reads 75°C. Alarm limit is 80°C. Is it an alarm?",
        "answer": False,
    },
    {
        "question": "Sensor T-2 reads 95°C. Alarm limit is 90°C. Is it an alarm?",
        "answer": True,
    },
    {
        "question": "Sensor T-3 reads 60°C. Alarm limit is 70°C. Is it an alarm?",
        "answer": False,
    },
    {
        "question": "Sensor T-4 reads 105°C. Alarm limit is 100°C. Is it an alarm?",
        "answer": True,
    },
    {
        "question": "Sensor T-5 reads 88°C. Alarm limit is 85°C. Is it an alarm?",
        "answer": True,
    },
]

pass_cnt= 0
fail_cnt= 0
correct_cnt= 0
wrong_cnt = 0
if __name__  == "__main__":
        for item in questions:
            q = item["question"]
            answer = item["answer"]
            try:
                result=get_alarm_answer(q)
                pass_cnt +=1
                if result.alarm == answer:
                     correct_cnt +=1
                     print(result)
                else:
                     wrong_cnt +=1
                     print("wrong  answer ",result)
            
            except Exception as error:
                fail_cnt +=1
                print("failed", error)
            time.sleep(2)

        print (f"number of passed questions is : {pass_cnt}\n"
               f"number of fail questions is :{fail_cnt}\n"
               f"number of correct answers is : {correct_cnt}\n"
               f"number of worng answers is :{wrong_cnt}\n"
               f"Average latency is :{sum(ai_store.latency)/len(ai_store.latency):.2f}s\n"
               f" total tokens used is : {sum(ai_store.log_tokens)}")

