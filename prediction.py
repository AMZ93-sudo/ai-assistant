
# list of tuple variable for Training data set 
training_data = [
    (15, "alarm"),
    (25, "alarm"),
    (35, "alarm"),
    (45, "alarm"),
    (55, "safe"),
    (65, "safe"),
]

test_data = [
    (10, "alarm"),
    (40, "alarm"),
    (49, "safe"),
    (75, "safe"),
]

state = "Validation"
#list of threshold
# threshold_list = [30,50,70]
def predict_alarm (distance_cm,threshold_cm):

    if distance_cm < threshold_cm:
        return "alarm"
    else:
        return "safe"

def predict_threshold_test (distance,trained_threshold):

    if distance < trained_threshold:
        return "alarm"
    else:
        return "safe"




# mistake= 0
# best_threshold = None
# best_mistakes = float("inf")
# for threshold in threshold_list:
#     for distance,label in training_data:
#         prediction= (predict_alarm(distance,threshold))
#         if prediction != label:
#             mistake+=1
#     if mistake < best_mistakes:
#         best_threshold = threshold
#         best_mistakes=mistake
#     mistake = 0


# # for validation of trained threshold
# validat_mistake=0
# count =0
# for distane,label in test_data:
#    count +=1
#    validation = predict_threshold_test(distane,30)
#    if validation != label:
#        validat_mistake +=1

# accuracy = (1- (validat_mistake/count) ) *100
# print(f"number of validate mistakes = {validat_mistake}, so the accuracy is {accuracy} %")
