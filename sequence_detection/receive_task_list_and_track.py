__author__ = 'mkv-aql'

from ProgressDetection.Task_List_Generator.class_Task_List_Generator_V3 import ObserverTaskManager
from queue import Queue
import time
import random
import threading
import json

task_list_1_dir = "../task_lists/Task_list_1.json"
task_list_2_dir = "../task_lists/Task_list_2.json"
task_list_3_dir = "../task_lists/Task_list_3.json"
task_list_4_dir = "../task_lists/Task_list_4.json"
task_list_5_dir = "../task_lists/Task_list_5.json"

# Create an instance of the class with the path to your JSON file
manager = ObserverTaskManager(json_file_path=task_list_1_dir)

# Run the function
task_list_generated = manager.generate_primitves()

ELEMENTS = ['a', 'b', 'c', 'd', 'e', 'f', 'g']
REFERENCE_LISTS = [
    ['a', 'c', 'd'],
    ['b', 'a', 'f', 'g'],
    ['a', 'c'],
    ['b', 'c']
]


with open(f'{task_list_1_dir}', 'r') as f:
    task_list = json.load(f)

task_list_reference = task_list["Task List for the worker"]

def producer(queue):
    """
    Thread function that continuously generates a random element
    every 2 or 3 seconds and puts it into the queue.
    """
    while True:
        elem = random.choice(ELEMENTS)
        queue.put(elem)
        print(f"[Producer] Generated element: {elem}")
        time.sleep(random.choice([1, 2])) # Sleep 2 or 3 seconds


def consumer(queue):
    """
    Thread function that consumes elements from the queue, tracks
    the sequence of the most recent elements, and checks for matches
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
                    print(f"[Consumer] Match found for sequence: {ref} — "
                          f"Recent stream: {recent_elements}")


def main():
    # A queue for thread-safe communication between producer and consumer
    q = Queue()

    # Create and start the producer and consumer threads
    t_producer = threading.Thread(target=producer, args=(q,), daemon=True)
    t_consumer = threading.Thread(target=consumer, args=(q,), daemon=True)

    t_producer.start()
    t_consumer.start()

    # Keep the main thread alive so producer/consumer can run indefinitely.
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")


if __name__ == '__main__':
    main()

