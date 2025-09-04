__author__ = 'mkv-aql'
from class_LSTM_V1_GPU import TaskClassifier
import json

with open(f'Task_list_1.json', 'r') as f:
    task_list = json.load(f)

loaded_clf = TaskClassifier.load_model("LSTM_model")
# Example input sequence
test_seq = ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"] # Pick up and place, with False positive "Apply pressure" and "Move" at the end
test_seq = ['Reach', 'Grasp', 'Move', 'Position', ''] # Pick up and place, with missing action "Release" at the end
test_seq = ['Reach', 'Grasp', 'Move', 'Position'] # Pick up and place, with missing action "Release" at the end
result = loaded_clf.predict(test_seq)
print("Predicted task:", result)

allowed_tasks = [
    # "Pick up and place",
    # "Measure distance",
    # "Hammering punch"
                 ]
allowed_tasks = list(task_list['Task list for the observer'].keys())[:]

prediction, confidence = loaded_clf.predict_with_filter(test_seq, allowed_tasks=allowed_tasks, min_confidence=0.3)
print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f}, Allowed tasks: {allowed_tasks}")


prediction, confidence = loaded_clf.predict_with_filter_and_confidence_boost(test_seq, allowed_tasks=allowed_tasks, min_confidence=0.0,
                                                                                  boosts={"Pick up and place": 3.0}  # External voting boost, multiply the confidence of the task by 2.0
                                                                                    )
print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f},  Allowed tasks: {allowed_tasks}")






print(f'size of workers task list: {len(task_list["Task List for the worker"])}')
# print(task_list['Task List for the worker'])

print(f'size of observers task list: {len(task_list["Task list for the observer"])}')


print(task_list['Task list for the observer'])

print(task_list['Task list for the observer'].keys())

print(list(task_list['Task list for the observer'].keys())[:])

print(task_list['Task list for the observer']['Pick up and place'])