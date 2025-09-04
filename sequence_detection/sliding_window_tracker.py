__author__ = 'mkv-aql'
import time
import random

# The pool of possible elements
ELEMENTS = ['a', 'b', 'c', 'd', 'e', 'f', 'g']

# Reference lists we want to detect
REFERENCE_LISTS = [
    ['a', 'c', 'd'],     # list_1
    ['b', 'a', 'f', 'g'], # list_2
    ['a','c']
    # Add more lists as needed
]

def random_element_generator():
    """
    Yields a random element from ELEMENTS every 2 or 3 seconds indefinitely.
    """
    while True:
        yield random.choice(ELEMENTS)
        time.sleep(random.choice([1, 2]))  # Sleep 2 or 3 seconds

def check_for_match(recent_elements, reference_lists):
    """
    Given the most recent elements and the reference lists,
    checks if the tail of 'recent_elements' matches any of the reference lists.
    """
    for ref in reference_lists:
        # Only check if we have enough recent elements
        if len(recent_elements) >= len(ref):
            # Compare the last len(ref) elements to the reference
            if recent_elements[-len(ref):] == ref:
                print(f"Match found for sequence: {ref} — Recent stream: {recent_elements}")

def main():
    # Create the generator
    generator = random_element_generator()

    # Keep track of recent elements up to the length of the longest reference list
    max_ref_length = max(len(lst) for lst in REFERENCE_LISTS)
    recent_elements = []

    for elem in generator:
        recent_elements.append(elem)

        # Trim to keep only the window size needed (for efficiency)
        if len(recent_elements) > max_ref_length:
            recent_elements.pop(0)

        print(f"Generated element: {elem}")  # For demo
        check_for_match(recent_elements, REFERENCE_LISTS)

if __name__ == "__main__":
    main()
