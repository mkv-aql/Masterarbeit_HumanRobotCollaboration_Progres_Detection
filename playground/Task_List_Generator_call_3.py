__author__ = 'mkv-aql'
from Task_List_Generator import Task_list

import json

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

task_handler = Task_list(
        task_list_original=task_list["Task list for the observer"]["Pick up and place"],
        no_same_beginning=1,  # Keep the first task in order
        no_same_ending=1,  # Keep the last task in order
        randomize=True  # Enable shuffling
    )

print("Original Task List:")
print(task_handler.org_task_list)
print("\nFirst Regenerated Task List:")
print(task_handler.first_regenerated)
print("\nFinal Regenerated Task List:")
print(task_handler.task_list_regenerated)