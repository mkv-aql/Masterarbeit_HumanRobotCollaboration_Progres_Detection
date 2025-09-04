__author__ = 'mkv-aql'
import random

def pick_random_element_from_list(input_list):
    """
    Pick a random element from a list and return it.
    """
    return random.choice(input_list)

# Test the function
list_ex = [1, 2, 3, 4, 5]
# print(pick_random_element_from_list(list_ex)) # Random element from the list