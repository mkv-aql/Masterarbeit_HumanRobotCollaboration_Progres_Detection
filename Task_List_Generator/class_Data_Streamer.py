__author__ = 'mkv-aql'
import time
import threading
from queue import Queue
import random

import settings
from ProgressDetection.Task_List_Generator.class_Task_List_Generator_V4 import TaskDistributionManager


class DataStreamManager:
    GLOBAL_DATA_EXPORT = Queue()  # Queue strictly for exporting list
    data_queue = Queue()  # Queue strictly for exporting list
    """
        This class manages:
          1) Spawning the data-streaming thread, which produces items (actions) and puts them into a queue.
          2) Spawning a 'generator' thread that continuously reads items from the queue and processes them.
          3) Running either indefinitely (run_time=0) or for a specified time in seconds.
        """

    def __init__(self,
                 run_time=settings.RUN_TIME,
                 simulated_delay_min=settings.SIMULATED_DELAY_MIN,
                 simulated_delay_max=settings.SIMULATED_DELAY_MAX):
        """
        :param run_time: How long (in seconds) to let the data streamer run. 0 => infinite.
        :param simulated_delay_min: Minimum delay used to simulate waiting on data before putting it in the queue.
        :param simulated_delay_max: Maximum delay used to simulate waiting on data before putting it in the queue.
        """
        self.run_time = run_time
        self.simulated_delay_min = simulated_delay_min
        self.simulated_delay_max = simulated_delay_max

        # Shared threading constructs
        # self.data_queue = Queue()
        self.stop_event = threading.Event()

        # Internal references to threads
        self.thread_streamer = None
        self.thread_generator = None

    def _data_stream(self):
        """
        A background method (run in a separate thread) that generates items from
        TaskDistributionManager and puts them into the data_queue with some simulated delay.
        """
        manager = TaskDistributionManager(
            task_list_dir=settings.TASK_LIST_DIR,
            json_name=settings.JSON_NAME,
            no_of_false_actions=settings.NO_OF_FALSE_ACTIONS,
            overlap=settings.OVERLAP,
            noise_probability=settings.NOISE_PROBABILITY
        )

        while not self.stop_event.is_set():
            # Acquire a fresh distribution each time
            result_distribution = manager.run(
                print_steps=settings.PRINT_STEPS,
                delay=settings.PRINT_STEPS_DELAY
            )
            # Put each item in the queue, simulating variable delays
            for elem in result_distribution:
                # Simulate waiting on data
                time.sleep(random.choice([self.simulated_delay_min, self.simulated_delay_max]))
                self.data_queue.put(elem)

    def _generator(self):
        """
        A background method (run in a separate thread) that listens to data_queue
        and prints out each element as it's received.
        """
        while True:
            item = self.data_queue.get()
            if item is None:
                # print("[Generator] Received None. Stopping generator thread.") # For testing
                break
            self.export_generator(item) # Send to exporter
            # print(f"[Generator] Generated element: {item}") # for testing

    def export_generator(self, item):
        """
        (Optional) Example method to transform or export data.
        This is where you'd implement any additional logic as needed.
        """
        global GLOBAL_DATA_EXPORT  # Create a new queue to export
        DataStreamManager.GLOBAL_DATA_EXPORT.put(item)

        return item

    def run(self):
        """
        Public method to start both the streamer and generator threads.
        If run_time is 0, run indefinitely until manually stopped.
        Otherwise, stop after `run_time` seconds.
        """
        # Create and start the threads
        self.thread_streamer = threading.Thread(
            target=self._data_stream,
            args=(),
            name="DataStreamerThread"
        )
        self.thread_generator = threading.Thread(
            target=self._generator,
            args=(),
            name="GeneratorThread",
            daemon=True
        )

        self.thread_streamer.start()
        self.thread_generator.start()

        if self.run_time > 0:
            print(f"[Main] Running for {self.run_time} seconds...")
            time.sleep(self.run_time)
            self.stop_event.set()
            # Insert a sentinel None to wake the generator thread so it can stop
            self.data_queue.put(None)

            # Wait for streamer to finish
            self.thread_streamer.join()
            # Generator thread is daemon, so it ends automatically when main thread exits
            print("[Main] Stopped after run_time seconds.")
        else:
            print("[Main] Running indefinitely (run_time=0). Press Ctrl+C to stop.")
            try:
                while True:
                    time.sleep(1)  # Keep main alive
            except KeyboardInterrupt:
                print("[Main] Caught KeyboardInterrupt. Stopping.")
                self.stop_event.set()
                self.data_queue.put(None)
                self.thread_streamer.join()
                # Daemon thread ends with the main process
                print("[Main] Exiting gracefully.")


# ------------------------------
# Example usage if you run this file directly
# ------------------------------
if __name__ == "__main__":

    # Example: run indefinitely with random delays of 2 or 3 seconds
    def caller():

        runner = DataStreamManager(run_time=0,
                                   simulated_delay_min=2,
                                   simulated_delay_max=3)


        runner.run() # Start the data streamer and generator threads


    def listener():
        # Example of a external listener
        while True:
            item = DataStreamManager.GLOBAL_DATA_EXPORT.get()
            if item is not None:
                print(f"[Listener] Generated element: {item}")
                # print(f"[Exported Generator] Generated element: {test}")

            else:

                print("Listener on standby...")

    thread_caller = threading.Thread(target=caller, args=())
    thread_listener = threading.Thread(target=listener, args=())

    thread_caller.start()
    thread_listener.start()

