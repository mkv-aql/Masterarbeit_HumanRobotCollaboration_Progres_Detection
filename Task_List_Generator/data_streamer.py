__author__ = 'mkv-aql'
from ProgressDetection.Task_List_Generator.class_Task_List_Generator_V4 import TaskDistributionManager
import time
import threading
from queue import Queue
import random
import settings

data_queue_export = Queue() # queue strictly for exporting list

def run_threaded_function(data_stream, run_time = settings.RUN_TIME,
                          simulated_delay_min = settings.SIMULATED_DELAY_MIN,
                          simulated_delay_max = settings.SIMULATED_DELAY_MAX):

    """
    run time 0 is infinite loop, else run for the specified time
    """

    # Data queueu to handle the queue in the data_stream function
    data_queue = Queue()

    stop_event = threading.Event()
    thread_1 = threading.Thread(target=data_stream, args=(stop_event, data_queue, simulated_delay_min, simulated_delay_max))
    thread_2 = threading.Thread(target=generator, args=(data_queue,))

    # Start the data stream thread
    thread_1.start()
    # Start the outputer thread
    thread_2.start()

    if run_time > 0:
        time.sleep(run_time)
        stop_event.set()
        thread_1.join()



def data_stream(stop_event, data_queue, simulated_delay_min, simulated_delay_max):
    """
    outputs the data_queue with a user made delay
    """
    manager = TaskDistributionManager(
        task_list_dir=settings.TASK_LIST_DIR, # "../task_lists"
        json_name=settings.JSON_NAME, #"Task_list_1.json"
        no_of_false_actions=settings.NO_OF_FALSE_ACTIONS,
        overlap=settings.OVERLAP,
        noise_probability=settings.NOISE_PROBABILITY
    )

    while not stop_event.is_set():
        # Run the process, printing each step with a small delay
        result_distribution = manager.run(print_steps=settings.PRINT_STEPS, delay=settings.PRINT_STEPS_DELAY)
        # print(result_distribution[0])
        # input into queue
        for i in range(len(result_distribution)):
            elem = result_distribution[i]
            # orig: Sleep 2 or 3 seconds | TO SIMULATE THE TIME IT TAKES TO GET THE DATA; REMOVE THIS LINE IN PRODUCTION
            time.sleep(random.choice([simulated_delay_min, simulated_delay_max]))
            data_queue.put(elem)

    """
    #Below is true actions without noise:
    
    dist_pro = manager.distribution_prob
    for sub_task in range(len(dist_pro)):
        print(f"- {dist_pro[sub_task]}")
        time.sleep(0.5)
        
"""

def generator(data_queue):
    """
    It stands by and "listens" to the data_queue and prints the data
    """
    while True:
        item = data_queue.get()
        if item is not None:
            # test = export_generator(item)
            print(f"[Generator] Generated element: {item}")
            # print(f"[Exported Generator] Generated element: {test}")
        else:

            print("Generator thread stopped")

        # time.sleep(0.5) # JUST TO SLOW DOWN OUTPUT; REMOVE THIS LINE IN PRODUCTION

def export_generator(item):
    """
    Export the generator function to be used in other modules, because put() and get() functions are not pickle-able
    """
    # print(f"[Exported Generator] Generated element: {item}")

    global data_queue_export # Create a new queue to export
    data_queue_export.put(item)

    return item

if __name__ == "__main__":
    run_threaded_function(data_stream, run_time = 0, simulated_delay_min = 2, simulated_delay_max = 3)

    """
        Below is an example of an external listener to the exported queue 
        """
    while True:
        item = data_queue_export.get()
        if item is not None:
            # test = export_generator(item)
            print(f"[Generator] Generated element: {item}")
            # print(f"[Exported Generator] Generated element: {test}")
        else:

            print("Generator thread stopped")