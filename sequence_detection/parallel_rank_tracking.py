__author__ = 'mkv-aql'
import time
import threading
from queue import Queue, Empty
import queue
import random


from ProgressDetection.Task_List_Generator.class_Task_List_Generator_V4 import TaskDistributionManager
from ProgressDetection.Task_List_Generator.class_Data_Streamer_V2 import DataStreamManager
from ProgressDetection.Task_List_Generator import settings
from ProgressDetection.sequence_detection import class_gather_sequences


# Private variables
RANK_1 = []
RANK_2 = []

def sort_to_rank(list):
    """
    will sort the list and return the rank 1 and rank 2.
    Example list: [['Position', 0.1], ['Release', 0.26], ['Reach', 0.15], ['Apply Pressure', 0.19], ['Move', 0.04], ['Grasp', 0.26]]
    """
    global RANK_1
    global RANK_2

    # get the highest confident level and the action and input into rank_1
    # RANK_1.append(max(list, key=lambda x: x[1]))
    RANK_1.append((max(list, key=lambda x: x[1]))[0]) # Append only the action_primitive without confidence level
    list.remove(max(list, key=lambda x: x[1])) # Removed the highest to get the second highest

    # get the second highest confident level and the action and input into rank_2
    # RANK_2.append(max(list, key=lambda x: x[1]))
    RANK_2.append((max(list, key=lambda x: x[1]))[0]) # Append only the action_primitive without confidence level

    print(f'\nRank 1 batch: {RANK_1}')
    print(f'Rank 2 batch: {RANK_2}\n')

    return RANK_1, RANK_2

def create_reference_list(chosen_task_list=1, window_size=2):
    """
    simply creates a reference list with chosen task list and window size
    """
    return class_gather_sequences.simple_create(chosen_task_list, window_size)

# Example: run indefinitely with random delays of 2 or 3 seconds
def caller(run_time=0):

    runner = DataStreamManager(run_time=run_time,
                               simulated_delay_min=1,
                               simulated_delay_max=3)

    runner.run()  # Start the data streamer and generator threads


def listener(batch_timeout=10, reference_list=None):
    """
    Example of an external listener.

    """
    global RANK_1
    global RANK_2

    RANK_1_RECENT = []
    RANK_2_RECENT = []

    max_ref_length = max(len(ref) for ref in reference_list[0])
    recent_elements = []

    # if max_ref_length is not None: # debugging purposes
    #     print(reference_list) # debugging purposes

    last_data_time = time.time() # Start timer

    while True:
        try:
            item = DataStreamManager.data_queue.get(timeout=batch_timeout)
            if item is None:
                item = None  # Reset the item, just for testing
                # print(f"[Exported Generator] Generated element: {test}")
                print("\n[Listener] on standby...\n")
                continue

            else:
                sort_to_rank(item.copy())
                print(f"[Listener] received element: {item}")

                # Append the action_primitive to the recent_elements
                RANK_1_RECENT.append(RANK_1[-1])
                RANK_2_RECENT.append(RANK_2[-1])
                # print("recent_elements: ", recent_elements) # debugging purposes

                # Keep only the window of elements needed
                if len(recent_elements) > max_ref_length:
                    recent_elements.pop(0)

                # Check if the tail matches any reference list
                for ref in reference_list[0]:
                    if len(RANK_1_RECENT) >= len(ref):
                        if RANK_1_RECENT[-len(ref):] == ref:
                            print(f"[Tracker] Match found for sequence: {ref} — "
                                  f"Recent stream: {RANK_1_RECENT}")




                # Reset the timer
                last_data_time = time.time()

        except queue.Empty:
            inactivity_duration = time.time() - last_data_time
            if inactivity_duration >= batch_timeout:
                # print(f"\n[Listener] No new data for {int(inactivity_duration)}s")
                print("\n[Listener] on standby...\n")
                # Reset the last_data_time to now after processing
                last_data_time = time.time()



if __name__ == '__main__':
    reference_list = create_reference_list(2, 2)
    print(reference_list[0]) # debugging purposes

    thread_caller = threading.Thread(target=caller, args=(0,))
    thread_listener = threading.Thread(target=listener, args=(5, reference_list))

    thread_caller.start()
    thread_listener.start()

    """
    Below is just an experiment of listener temporarily not getting the data
    """
    # time.sleep(60)
    # # stop the caller thread
    # thread_caller.join()
    # # Rerun the caller thread
    # thread_caller = threading.Thread(target=caller, args=(0,)) # only for testing purposes
    # thread_caller.start()


