__author__ = 'mkv-aql'

import threading

from ProgressDetection.Task_List_Generator import class_Task_List_Generator_V5 as generator
from ProgressDetection.Filter import filter
from ProgressDetection.Buffer_and_Seperator import class_Buffer_and_Seperator as bas
from ProgressDetection.Hidden_Markov_Model import class_HMM_V1 as hmm
import matplotlib.pyplot as plt
import matplotlib.animation as animation



if __name__ == '__main__':
    """
    # VISUAL OUTPUT
    def display_task_name(simulator):
        fig, ax = plt.subplots()

        # Place window on right side
        # Move the window to a specific screen position (e.g., right side)
        manager = plt.get_current_fig_manager()
        try:
            # This works only if using the TkAgg backend
            manager.window.wm_geometry("+200+100")  # "+X+Y" → e.g., 1000px from left, 100px from top

            # Keep window always on top
            manager.window.wm_attributes("-topmost", 1)
        except Exception as e:
            print(f"[WARNING] Could not reposition window: {e}")

        text = ax.text(0.5, 0.5, '', fontsize=20, ha='center', va='center')
        ax.set_axis_off()
        fig.canvas.manager.set_window_title("Current Task")

        def update(frame):
            task_name = simulator.chosen_task_name or 'Waiting...'
            text.set_text(f"Task: {task_name}")
            return [text]

        ani = animation.FuncAnimation(fig, update, interval=500, blit=True)
        plt.tight_layout()
        plt.show()
        """


    # GENERATOR / SIMULATOR / SERVER
    simulator = generator.TaskDistributionManager(
        task_list_dir="task_lists",
        json_name="Task_list_1.json",
        no_of_false_actions=2,
        no_of_none_actions=2,
        overlap=0, # normally 10
        noise_probability=0, # normally 10
        normalized=True,
        sequence_randomized=False,
        debugging_enabled=True,  # Set to True for debugging
        create_repeaters_enabled=True,  # True to enable repeaters
        add_jitters_to_created_repeaters=True,  # True to enable jitters
        frames_per_second=15,  # Set to 30 FPS to mimick the video stream
        time_per_actions=5,  # To simulate the time taken for each action being done
        randomize_time_per_actions_range=5 # Range value to randomize the time taken for each action being done, 0 means no randomization. Ex: 5 means -5 to +5 seconds randomization range.
                                                                  )
    # Running locally
    # result_distribution = simulator.run(print_steps=True, delay=0)

    # Running with sockets
    server = generator.TaskDistributionServer(simulator, continuous_mode=True)  # continuous_mode=True to loop through all tasks

    """
    # Start the live plot in a separate thread
    plot_thread = threading.Thread(target=display_task_name, args=(simulator,), daemon=True)
    plot_thread.start()
"""

    # Start plot thread
    server.start_live_plot(simulator) # send simulator to the live plot
    # Start the server
    server.start_server()
    server.stream_actions()







