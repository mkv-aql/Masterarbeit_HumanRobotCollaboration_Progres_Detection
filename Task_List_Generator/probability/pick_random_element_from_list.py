__author__ = 'mkv-aql'
import random

def pick_random_element_from_list(input_list):
    """
    Pick a random element from a list and return it.
    """
    return random.choice(input_list)


def pick_from_start_element_of_list(input_list, step=0):
    """
    Pick a from start element from a list and return it.
    Or
    Pick from the determined step element from a list and return it.
    """
    return input_list[step]


if __name__ == '__main__':
    # Test the function
    list_ex = [1, 2, 3, 4, 5]

    cache_list = [] # Cache list to store the elements picked from the list

    print(pick_random_element_from_list(list_ex)) # Random element from the list

    print(pick_from_start_element_of_list(list_ex)) # sequential element from the list

    # Removing the first element of list_ex
    list_ex.pop(0)
    print(pick_from_start_element_of_list(list_ex)) # sequential element from the list#
    # Removing the first element of list_ex
    list_ex.pop(0)
    print(pick_from_start_element_of_list(list_ex)) # sequential element from the list

    # Move the first element of list_ex to the cache_list
    cache_list.append(pick_from_start_element_of_list(list_ex))
    print(cache_list)

    # Removing the first element of list_ex
    list_ex.pop(0)
    print(pick_from_start_element_of_list(list_ex))  # sequential element from the list
    # Move the first element of list_ex to the cache_list
    cache_list.append(pick_from_start_element_of_list(list_ex))
    print(cache_list)
