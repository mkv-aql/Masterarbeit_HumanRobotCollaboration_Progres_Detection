__author__ = 'mkv-aql'
import json

task_lists_dir = 'ProgressDetection\\task_lists'
task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

print(f'size of workers task list: {len(task_list["Task List for the worker"])}')
# print(task_list['Task List for the worker'])

print(f'size of observers task list: {len(task_list["Task list for the observer"])}')

for task in task_list["Task list for the observer"]:
    print(task)

print(task_list['Task list for the observer']['Pick up and place'])

ex_1 = []
ex_2 = []

ex_1.append("A")
ex_1.append(["B", "C"])

ex_2.extend("C")
ex_2.extend(["D", "E"])

print(ex_1)
print(ex_2)

