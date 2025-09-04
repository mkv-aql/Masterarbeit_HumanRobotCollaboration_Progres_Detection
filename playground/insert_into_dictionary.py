__author__ = 'mkv-aql'
import json
import random
import time

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

print("Type check:")
print(f'task_list_level_1 type: {type(task_list)}')
print(f'task_list_level_2 type: {type(task_list["Task list for the observer"])}')
print(f'task_list_level_3 type: {type(task_list["Task list for the observer"]["Pick up and place"])}')

def insert_at_random_position(collection, key_or_item, value=None):
    """
    Insert an element at a random position in a list or dictionary.

    - If 'collection' is a list, 'key_or_item' is the item to be inserted
      and 'value' is ignored.
    - If 'collection' is a dict, 'key_or_item' is treated as the new key,
      and 'value' is treated as the new value.
    """
    if isinstance(collection, list):
        # Insert the single item at a random index
        random_index = random.randint(0, len(collection))
        collection.insert(random_index, key_or_item)
        return collection

    elif isinstance(collection, dict):
        # Insert the (key, value) pair at a random index
        if value is None:
            raise ValueError("For dictionaries, you must provide both key and value.")

        items = list(collection.items())
        random_index = random.randint(0, len(items))
        items.insert(random_index, (key_or_item, value))
        return dict(items)

    else:
        raise TypeError("This function only supports insertion into list or dict.")

# Example usage:
my_dict = task_list["Task list for the observer"]["Pick up and place"]
# my_dict = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
my_dict = {'Reach': 99, 'Grasp': 88, 'Move': 21, 'Position': 95, 'Apply Pressure': 90, 'Release': 74}
print("Before:", my_dict)

my_dict = insert_at_random_position(my_dict, 'example', 11)
print("After:", my_dict)
