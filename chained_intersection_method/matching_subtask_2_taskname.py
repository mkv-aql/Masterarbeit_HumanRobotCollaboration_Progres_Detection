__author__ = 'mkv-aql'
import json

task_lists_dir = '../task_lists'
with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)



# Extract the task list for the observer
observer_task_list = task_list["Task list for the observer"]

# Function to find the corresponding Task Name for a given Sub Task
def find_task_name(sub_task_to_match):
    matching_task_names = []
    for task_name, sub_tasks in observer_task_list.items():
        if sub_task_to_match in sub_tasks:
            matching_task_names.append(task_name)
    return matching_task_names

# Example Sub Task to match
sub_task_to_find = "Apply Pressure"

# Find the matching Task Names
matching_tasks = find_task_name(sub_task_to_find)

# Print the results
if matching_tasks:
    print(f'Sub Task "{sub_task_to_find}" is found in the following Task Name(s):')
    for task in matching_tasks:
        print(f"- {task}")
else:
    print(f'Sub Task "{sub_task_to_find}" does not match any Task Name.')


