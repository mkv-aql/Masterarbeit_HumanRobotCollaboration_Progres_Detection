import time
import random
import threading
from queue import Queue

ELEMENTS = ['a', 'b', 'c', 'd', 'e', 'f', 'g']
REFERENCE_LISTS = [
    ['a', 'c', 'd'],
    ['b', 'a', 'f', 'g'],
    ['a', 'c'],
    ['b', 'c']
]



def generator(queue):
    """
    generate random element every fwe seconds from ELEMENTS
    """
    while True:
        elem = random.choice(ELEMENTS)
        queue.put(elem)
        print(f"[Generator] Generated element: {elem}")
        time.sleep(random.choice([1, 2])) # Sleep 1 or 2 seconds, originially 2 or 3


def tracker(queue):
    """
    takes elements from the queue. tracks the sequence of the most recent elements, and checks for matches
    with REFERENCE_LISTS.
    """
    max_ref_length = max(len(ref) for ref in REFERENCE_LISTS)
    recent_elements = []

    while True:
        elem = queue.get()  # Block until there's an item
        recent_elements.append(elem)

        # Keep only the window of elements needed
        if len(recent_elements) > max_ref_length:
            recent_elements.pop(0)

        # Check if the tail matches any reference list
        for ref in REFERENCE_LISTS:
            if len(recent_elements) >= len(ref):
                if recent_elements[-len(ref):] == ref:
                    print(f"[Tracker] Match found for sequence: {ref} — "
                          f"Recent stream: {recent_elements}")


def main():
    q = Queue() # A queue for thread-safe communication between producer and consumer

    t_generator = threading.Thread(target=generator, args=(q,), daemon=True)
    t_tracker = threading.Thread(target=tracker, args=(q,), daemon=True)

    t_generator.start()
    t_tracker.start()


    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")


if __name__ == '__main__':
    main()
