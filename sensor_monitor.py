from pydantic import BaseModel, Field,NonNegativeInt
# from ai_helper import open_cv_file
from prediction import predict_alarm

#invalidation counter
invalid_rows = 0
#open input csv file for sesnor measurements
# sensor_data = open_cv_file("measurements.csv")

#alarm finding counter
alarm_cnt = 0
# counter dict 
status = {"SAFE": 0, "WARNING": 0, "STOP": 0}


class SensorMeasurement(BaseModel):
    # data: list[NonNegativeInt] =Field(min_length=1)
    data :int = Field(ge=0)

def classify_distance(distance:int)->str:

    if distance < 0:
        raise ValueError("invalid distances value")
    elif distance >= 0 and distance < 60 :
        status["STOP"]+=1
        return "STOP"
    elif distance >= 60 and distance <=150:
        status["WARNING"]+=1
        return "WARNING"
    else:
        status["SAFE"]+=1
        return "SAFE"

# for row_dict in sensor_data:
#     for column_name,value in row_dict.items():
#         try:

#             reading=SensorMeasurement(data = value)
#         except ValueError as error:
#             invalid_rows +=1
#             print("invalid row data")
#         else:
#             print(classify_distance(reading.data))


#display the alarm counter in given measurements
# for data in sensor_data:
#     for column_name,value in data.items():
#         #check the measurment against pre-defined threshold of 50cm
#         # value is in string type as its the key value from dict
#         result= predict_alarm(int(value),50)
#         if result =="alarm":
#             alarm_cnt +=1

# print(f'number of alarm count is {alarm_cnt}')
