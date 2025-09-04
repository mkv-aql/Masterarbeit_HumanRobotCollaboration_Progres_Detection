__author__ = 'mkv-aql'
import json
from Task_List_Generator import Task_list

import json

# Example JSON task list
task_list_json = '''
[
    {"action": "reach", "object": "tool1"},
    {"action": "grab", "object": "tool1"},
    {"action": "put", "object": "object1"},
    {"action": "reach", "object": "tool2"},
    {"action": "grab", "object": "tool2"},
    {"action": "put", "object": "object2"}
]
'''

# Parse the JSON into a Python list of tasks
task_list = json.loads(task_list_json)

# Example usage of the Task_list class
if __name__ == "__main__":
    # Initialize Task_list with options
    task_handler = Task_list(
        task_list_original=task_list,
        no_same_beginning=1,  # Keep the first task in order
        no_same_ending=1,  # Keep the last task in order
        randomize=True  # Enable shuffling
    )

    # Access the regenerated task list
    print("Original Task List:")
    print(task_handler.org_task_list)
    print("\nFirst Regenerated Task List:")
    print(task_handler.first_regenerated)
    print("\nFinal Regenerated Task List:")
    print(task_handler.task_list_regenerated)

    # Example board dimensions and number of holes for `dimension_changer`
    board_dimensions = [[60, 60], [70, 80], [90, 70]]
    number_of_holes = 5

    # Simulate hole placement
    task_handler.dimension_changer(board_dimensions, number_of_holes)

