__author__ = 'mkv-aql'
import json

task_lists_dir = '../task_lists'
with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

# Extract the task list for the observer
observer_task_list = task_list["Task list for the observer"]


sub_task_to_find = ["Reach","Grasp","Move","Position","Apply Pressure",
			"Position","Apply Pressure","Position","Apply Pressure","Position","Apply Pressure",
			"Position","Apply Pressure","Position","Apply Pressure","Position","Apply Pressure","Move","Release"]

# Initialize all Task Names as potential matches
potential_task_names = set(observer_task_list.keys())

# Iterate through the sub-task list and filter Task Names based on sequence
for step, sub_task in enumerate(sub_task_to_find, 1):
    print(f"Step {step}: Matching Sub Task '{sub_task}'")
    matching_task_names = set()

    for task_name in potential_task_names:
        sub_tasks = observer_task_list[task_name]
        if len(sub_tasks) >= step and sub_tasks[step - 1] == sub_task:
            matching_task_names.add(task_name)

    print(f'Size of matching Task Names: {len(matching_task_names)}')
    print(f" - Matching Task Names: {', '.join(matching_task_names)}\n")

    # Update the potential matches
    potential_task_names = matching_task_names

    # If only one Task Name is left, break the loop
    if len(potential_task_names) == 1:
        break

# Print the final result
if len(potential_task_names) == 1:
    print(f"\nFinal Task Name: {list(potential_task_names)[0]}")
else:
    print("\nCould not narrow down to a single Task Name.")