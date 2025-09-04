__author__ = 'mkv-aql'
import json
from Task_List_Generator import Task_list

# Example JSON task list
task_list_json = """
[
    {"task1": "reach", "details": {"object": "box"}},
    {"task2": "grab", "details": {"object": "box"}},
    {"task3": "put", "details": {"object": "box", "location": "table"}},
    {"task4": "reach", "details": {"object": "tool"}},
    {"task5": "grab", "details": {"object": "tool"}}
]
"""

# Load JSON into a Python list
task_list = json.loads(task_list_json)

# Initialize the Task_list class
# Let's keep the first 2 tasks and the last task in their original positions, and randomize the rest
task_manager = Task_list(task_list, no_same_beginning=2, no_same_ending=1, randomize=True)

# Access the regenerated task list
print("Original Task List:")
print(task_manager.org_task_list)

print("\nFirst Regenerated Task List:")
print(task_manager.first_regenerated)

print("\nFinal Regenerated Task List:")
print(task_manager.task_list_regenerated)

# Example of using the dimension_changer method
board_dimensions = [[60, 60], [70, 80], [90, 70]]  # Example board dimensions
number_of_holes = 5  # Example number of holes to place

# Generate random hole placements
task_manager.dimension_changer(board_dimensions, number_of_holes)
