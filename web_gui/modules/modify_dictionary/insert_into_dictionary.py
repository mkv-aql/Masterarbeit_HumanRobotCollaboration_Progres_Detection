__author__ = 'mkv-aql'
import random

# def insert_at_random_position(d, new_key, new_value):
#     """
#     Insert a new (key, value) pair into dictionary d at a random position,
#     preserving the exact order of the existing keys.
#     """
#     # Number of existing items
#     size = len(d)
#     # Choose a random insertion index from 0 to size (inclusive)
#     random_index = random.randint(0, size)
#
#     new_dict = {}
#     idx = 0
#
#     # Walk through original dictionary in order, adding items to new_dict.
#     for key, value in d.items():
#         # When we reach the random insertion index, put our new key-value pair in.
#         if idx == random_index:
#             new_dict[new_key] = new_value
#         new_dict[key] = value
#         idx += 1
#
#     # If random_index == len(d), we never inserted, so we insert at the end here.
#     if random_index == size:
#         new_dict[new_key] = new_value
#
#     return new_dict

def insert_at_random_position(collection_list, key_or_item, value=None):
    """
    Insert an element at a random position in a list or dictionary.

    - If 'collection' is a list, 'key_or_item' is the item to be inserted
      and 'value' is ignored.
    - If 'collection' is a dict, 'key_or_item' is treated as the new key,
      and 'value' is treated as the new value.
    """
    # Not altering the original collection, so we can just return the result
    if collection_list is None:
        raise ValueError("Collection cannot be None.")
    else:
        collection = collection_list.copy()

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