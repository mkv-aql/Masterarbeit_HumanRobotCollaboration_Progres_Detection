__author__ = 'mkv-aql'
from Task_List_Generator import Task_list

import json

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

# Extract the task list for the observer
observer_task_list = task_list["Task list for the observer"]

# Convert the observer task list into a flat list for randomization
observer_task_flat_list = []
for category, tasks in observer_task_list.items():
    observer_task_flat_list.append({
        "category": category,
        "tasks": tasks
    })

# Initialize the Task_list class
# For example, keep the first 2 categories and the last 1 category in their original positions
task_manager = Task_list(
    observer_task_flat_list,
    no_same_beginning=2,
    no_same_ending=1,
    randomize=True
)

# Print the results
print("Original Task List for Observer:")
for task in task_manager.org_task_list:
    print(f"- {task['category']}: {task['tasks']}")

print("\nFirst Regenerated Task List for Observer:")
for task in task_manager.first_regenerated:
    print(f"- {task['category']}: {task['tasks']}")

print("\nFinal Regenerated Task List for Observer:")
for task in task_manager.task_list_regenerated:
    print(f"- {task['category']}: {task['tasks']}")