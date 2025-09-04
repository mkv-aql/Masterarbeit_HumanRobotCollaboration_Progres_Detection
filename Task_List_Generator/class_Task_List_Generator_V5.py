__author__ = 'mkv-aql'

import copy
import json
import random
import time
import queue
import threading
import socket
import matplotlib.pyplot as plt
import matplotlib.animation as animation


class TaskDistributionManager:
    """
    This class encapsulates all the logic for:
      1) Loading a task list from a JSON file
      2) Gathering all unique actions, include 'None' actions into the unique actions
      3) Generating 'true' actions (high probability) and 'noise' actions (low probability)
      4) Creating a distribution of probabilities
      5) Optionally inserting noise actions into that distribution

    If no_of_false_actions is 0, run() returns the distribution without extra noise.
    Otherwise, run() returns a distribution with noise inserted.
    """

    def __init__(self, task_list_dir,
                 json_name,
                 no_of_false_actions=0,
                 no_of_none_actions=0,
                 overlap=0,
                 noise_probability=0,
                 normalized=False,
                 sequence_randomized=False,
                 debugging_enabled=False,
                create_repeaters_enabled=False,
                add_jitters_to_created_repeaters=False,
                frames_per_second=1,
                time_per_actions=1,
                randomize_time_per_actions_range=0,
                 ):
        """
        :param task_list_dir: Directory path where the JSON file is located
        :param json_name: Name of the JSON file
        :param no_of_false_actions: Number of false (noise) actions to insert into distribution
        :param overlap: Used to modify overlap in apply_prob function
        :param noise_probability: Used to modify noise probability in apply_prob function
        :param normalized: Whether to normalize the probabilities in the final distribution
        """
        self.task_list_dir = task_list_dir
        self.json_name = json_name

        self.no_of_false_actions = no_of_false_actions
        self.no_of_none_actions = no_of_none_actions
        self.overlap = overlap
        self.noise_probability = noise_probability
        self.normalized = normalized
        self.sequence_randomized = sequence_randomized
        self.show_debugging = debugging_enabled
        self.create_repeaters_enabled = create_repeaters_enabled
        self.add_jitters_to_created_repeaters = add_jitters_to_created_repeaters
        self.frames_per_second = frames_per_second
        self.time_per_actions = time_per_actions
        self.randomize_time_per_actions_range = randomize_time_per_actions_range

        # initialize step for sequence_randomized=False
        self.step = 0

        #initialize the randomization of time_per_actions
        self.original_time_per_actions = time_per_actions  # Preserve base value

        # Loaded data
        self.task_list = None
        self.action_names = []

        # Internal results
        self.chosen_task_name = None
        self.action_prob_true = []
        self.action_prob_noise = []
        self.distribution_prob = []
        self.distribution_prob_w_noise = []
        self.final_distribution = []

        # Immediately load and prepare data
        self._load_task_list()
        self._prepare_action_names()



    def _load_task_list(self):
        """Load the task list from the specified JSON file into self.task_list."""
        json_path = f"{self.task_list_dir}\\{self.json_name}"
        with open(json_path, 'r') as f:
            data = json.load(f)
        self.task_list = data["Task list for the observer"]

    def _prepare_action_names(self):
        """
        Collect all unique action names from the entire task list.
        Include 'None' actions into the unique actions.
        """
        action_set = set()
        for task_name in self.task_list:
            for sub_task in self.task_list[task_name]:
                action_set.add(sub_task)
        self.action_names = list(action_set)

        # Add 'None' action
        self.action_names.append('None') # None action

        # print(f'[DEBUGGING] Unique action names: {self.action_names}')  # Debugging

    def _get_action_prob_noise(self):
        """
        Create a list of false actions with probability 'low'.
        Format: [[action_name, probability_value], ...]
        """
        self.action_prob_noise = []
        for name in self.action_names:
            self.action_prob_noise.append([name, self._apply_prob(priority='low',
                                                            overlap=self.overlap,
                                                            noise_probability=self.noise_probability)])



    def _get_random_task_true_actions(self):
        """
        If sequence_randomized is True, pick a random task and create a list of true actions (probability 'high').

        If sequence_randomized is False, pick the first task and create a list of true actions (probability 'high').
        """
        if self.sequence_randomized:
            self.chosen_task_name = self._pick_random_element_from_list(list(self.task_list.keys()))
            if self.show_debugging:
                print("\n[DEBUGGING] DEBUGGING ENABLED ...........................")  # Debugging
                print(f"[DEBUGGING] Sequence Type: RANDOM")  # Debugging
                print(f"[DEBUGGING] chosen_task_name = {self.chosen_task_name}")  # Debugging
                print(f"[DEBUGGING] Final distribution length: {len(self.final_distribution)}")
                print(f"[DEBUGGING] Final sample frame: {self.final_distribution[0] if self.final_distribution else 'Empty'}\n")
        else:
            self.chosen_task_name = self._pick_from_start_element_of_list(list(self.task_list.keys()), step=self.step)
            self.step += 1
            if self.show_debugging:
                print("\n[DEBUGGING] DEBUGGING ENABLED ............................")  # Debugging
                print("[DEBUGGING] Sequence Type: NORMAL") # Debugging
                print(f"[DEBUGGING] chosen_task_name = {self.chosen_task_name}") # Debugging
                print(f"[DEBUGGING] Final distribution length: {len(self.final_distribution)}")
                print(f"[DEBUGGING] Final sample frame: {self.final_distribution[0] if self.final_distribution else 'Empty'}\n")

        chosen_sub_tasks = self.task_list[self.chosen_task_name]
        self.action_prob_true = []

        for action in chosen_sub_tasks:
            self.action_prob_true.append([action, self._apply_prob(priority='high',
                                                             overlap=self.overlap,
                                                             noise_probability=self.noise_probability)])



    def _create_distribution_prob(self):
        """
        Build distribution_prob: for each 'true' action in action_prob_true,
        we create a list of all actions with probability 'low', but replace the
        matching action with its 'high' probability.
        """
        self.distribution_prob = []

        for true_action in self.action_prob_true:
            # Build a base list of actions with 'low' prob
            temp_list = self._get_action_names_with_probability_and_overlap()

            # Replace any that match the current true action
            # Format: [action_name, probability_value]
            matching_items = [item for item in temp_list if item[0] == true_action[0]]
            for match in matching_items:
                temp_list.remove(match)
            temp_list.append(true_action)

            self.distribution_prob.append(temp_list)

        if self.normalized:
            for i in range(len(self.distribution_prob)):
                self.distribution_prob[i] = self._normalize_list(self.distribution_prob[i])


    def _insert_false_actions_into_distribution_prob(self):
        """
        Insert false (noise) actions into distribution_prob a specified number of times.
        Each insertion is a random choice of the entire 'low' actions list.
        """
        self.distribution_prob_w_noise = self.distribution_prob
        for _ in range(self.no_of_false_actions):
            # Create an entire list of 'low' prob actions again
            action_names_prob = self._get_action_names_with_probability_and_overlap()
            # Insert that list at a random position in the distribution
            self.distribution_prob_w_noise = self._insert_at_random_position(self.distribution_prob_w_noise,
                                                                       action_names_prob)

        if self.normalized:
            for i in range(len(self.distribution_prob_w_noise)):
                self.distribution_prob_w_noise[i] = self._normalize_list(self.distribution_prob_w_noise[i])

    def _insert_none_actions_into_distribution_prob(self):
        """
        Insert 'none' actions into distribution_prob a specified number of times.

        """
        # none = [['None', 0.99]] # Original, but not correct to the actual detector
        none = [['None', 0.99],['Release', 0.0],
                ['Move', 0.0], ['Grasp', 0.0],
                ['Position', 0.0], ['Reach', 0.0],
                ['Apply Pressure', 0.0]]  # None action
        for _ in range(self.no_of_none_actions):
            # Insert that list at a random position in the distribution
            self.distribution_prob_w_noise = self._insert_at_random_position(self.distribution_prob_w_noise,
                                                                       none)


    def _get_action_names_with_probability_and_overlap(self):
        """
        Create a list of actions with probability 'low', using overlap and noise_probability settings.
        Format: [[action_name, probability_value], ...]
        """
        action_names_prob = []
        for name in self.action_names:
            action_names_prob.append([name, self._apply_prob(priority='low',
                                                       overlap=self.overlap,
                                                       noise_probability=self.noise_probability)])
        return action_names_prob

    # --------------------------------------------------------------------
    # Basic functions, START
    # originally imported from other modules, now in local class
    # --------------------------------------------------------------------

    def _apply_prob(self, priority, overlap=0, noise_probability=0):
        """
                overlap is the amount of overlap between the two lists.
                higher overlap means the 'false' actions will have a likely higher probability of being chosen.
                simply, higher overlap means higher noise.
        """

        if priority == 'high':
            probability = random.randint(80, 100)
        if priority == 'low':
            probability = random.randint(0 + noise_probability, 50 + overlap + noise_probability)
        return probability

    def _insert_at_random_position(self, collection_list, key_or_item, value=None):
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

    def _normalize_list(self, list):
        """
        Takes a list: [['action_1', 1],['action_2', 3]]
        Returns a normalized list: [['action_1', 0.25],['action_2', 0.75]]
        """
        sum = 0
        for i, j in list:
            sum += j
        for i in range(len(list)):
            list[i][1] = list[i][1] / sum
            # limit to 2 decimal places
            list[i][1] = round(list[i][1], 2)
        return list

    def _pick_random_element_from_list(self, input_list):
        """
        Pick a random element from a list and return it.
        """
        return random.choice(input_list)

    def _pick_from_start_element_of_list(self, input_list, step=0):
        """
        Pick a from start element from a list and return it.
        Or
        Pick from the determined step element from a list and return it.
        """
        return input_list[step]

    # --------------------------------------------------------------------
    # Basic functions, END
    # --------------------------------------------------------------------

    def create_repeaters(self, action_list):
        """
        Takes in the final distribution list and creates repeaters, by duplicating the actions
        """
        local_action_list = []

        # Loop throguh the action list, and duplicate each line 30 times
        for i in range(len(action_list)):
            # Duplicate the action 30 times
            for _ in range(self.frames_per_second*self.time_per_actions):
                # local_action_list.append(action_list[i])
                local_action_list.append(copy.deepcopy(action_list[i]))  # Deepcopy

        # print("action_list:\n", local_action_list) # Debugging

        self.final_distribution = local_action_list

    def _add_noise(self):
        """
        Modify the distribution by randomly changing the confidence level by jittering it.
        But if the action is [['None', 0.99]], skip it.
        If action is [[['Apply Pressure', 0.05], ['Position', 0.02], ['Release', 0.12], ['Grasp', 0.2], ['Move', 0.05], ['None', 0.09], ['Reach', 0.46]],] then add jitters to all
        """
        # print(f'self.final_distribution[0]:\n', self.final_distribution[0])  # Debugging
        # print(f'self.final_distribution[0][1]:\n', self.final_distribution[0][0])  # Debugging
        # print(f'self.final_distribution[0][1][1]:\n', self.final_distribution[0][0][1])  # Debugging
        # print(f'Check type of self.final_distribution[0][1]:\n', type(self.final_distribution[0][0]))  # Debugging
        # print(f'Check type of self.final_distribution[0][1][1]:\n', type(self.final_distribution[0][0][1]))  # Debugging

        for i in range(len(self.final_distribution)):
            for j in range(len(self.final_distribution[i])):
                # Check if the action is 'None'
                if self.final_distribution[i][j][0] == 'None':
                    continue
                # Get the current probability value
                current_probability = self.final_distribution[i][j][1]
                # print(f'current_probability: {current_probability}')  # Debugging
                # Generate a random jitter value
                jitter = random.uniform(-0.05, 0.05)
                # Apply the jitter to the current probability
                new_probability = current_probability + jitter
                # limit to 2 decimal places
                new_probability = round(new_probability, 2)
                # Ensure the new probability is within the range [0, 1]
                new_probability = max(0, min(1, new_probability))
                # print(f'new_probability: {new_probability}')  # Debugging
                # Update the action with the new probability
                # j[1] = new_probability
                # print(f'self.final_distribution[i][j] before: {self.final_distribution[i][j]}')  # Debugging
                self.final_distribution[i][j][1] = new_probability
                # print(f'self.final_distribution[i][j] after: {self.final_distribution[i][j]}')  # Debugging

        # print('self.final_distribution:\n', self.final_distribution)  # Debugging
        # print('self.final_distribution type\n', type(self.final_distribution))  # Debugging

    

    def run(self, print_steps=False, delay=0.0):
        """
        Orchestrate the steps to get either:
          - distribution_prob (if no_of_false_actions == 0), or
          - distribution_prob_w_noise (if no_of_false_actions > 0).

        :param print_steps: Whether to print the distribution steps as they are created.
        :param delay: Time delay between printing lines, if print_steps=True.
        :return: The final distribution list (without noise if no_of_false_actions=0,
                 or with noise if no_of_false_actions>0).
        """
        # Reset randomized time per actions before each run
        if self.randomize_time_per_actions_range > 0:
            self.time_per_actions = self.original_time_per_actions + random.randint(
                -self.randomize_time_per_actions_range,
                self.randomize_time_per_actions_range)
            # Ensure it's at least 1 to avoid empty repeaters
            self.time_per_actions = max(1, self.time_per_actions)
        else:
            self.time_per_actions = self.original_time_per_actions

        # 0) Initialize the final distribution
        self.final_distribution = []

        # 1) Generate noise actions
        self._get_action_prob_noise()

        # 2) Pick a random task and build the 'true' actions
        self._get_random_task_true_actions()

        # 3) Create the distribution of probabilities (base)
        self._create_distribution_prob()

        # 4) If the user wants noise, insert noise actions
        if self.no_of_false_actions > 0:
            self._insert_false_actions_into_distribution_prob()
            self.final_distribution = self.distribution_prob_w_noise
        else:
            self.final_distribution = self.distribution_prob

        # 5) If the user wants 'none' actions, insert them
        if self.no_of_none_actions > 0:
            self._insert_none_actions_into_distribution_prob()
            self.final_distribution = self.distribution_prob_w_noise


        # 6) If the user wants to create repeaters, duplicate the actions
        if self.create_repeaters_enabled:
            self.create_repeaters(self.final_distribution)

        # 7) If the user wants to add jitters to the created repeaters, add jitters
        if self.add_jitters_to_created_repeaters:
            self._add_noise()

        # 8) If the user wants to print the results, print them
        if print_steps:
            self._print_results(self.final_distribution, delay)


        return self.final_distribution

    def _print_results(self, distribution_list, delay):
        """
        Optional helper to print the final distribution line by line.
        """
        print("\nChosen Task:", self.chosen_task_name)
        if self.no_of_false_actions > 0:
            print("Detected Task distribution probability with noise:")
        else:
            print("Detected Task distribution probability (no extra noise):")

        for i, item in enumerate(distribution_list):
            print(f"{i + 1}. {item}")
            if delay > 0:
                time.sleep(delay)





# ----------------------------------------------------------------
# Example usage
# ----------------------------------------------------------------


class TaskDistributionServer:
    def __init__(self, simulator, host='localhost', port=5005, continuous_mode=False):
        # Save simulator and socket configuration
        self.simulator = simulator
        self.host = host
        self.port = port
        self.continuous_mode = continuous_mode

        # Placeholder for client connection
        self.client_conn = None
        self.client_addr = None

        # Create TCP socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Allow reusing address (in case of restart without delay)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def start_server(self):
        # Bind to specified host/port and start listening for one connection
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)

        print(f"[SERVER] Listening on {self.host}:{self.port}")

        while True:
            try:
                # Accept a new client connection
                self.client_conn, self.client_addr = self.server_socket.accept()
                print(f"[SERVER] Connected by {self.client_addr}")
                break
            except Exception as e:
                # Retry on error
                print(f"[SERVER] Connection error: {e}")
                time.sleep(1)

    def stream_actions(self):
        """
        Continuously send action distributions to the connected client.
        If continuous_mode is True, loop through all tasks one after another.
        Otherwise, just send the distribution for one task and stop.
        """
        if not self.client_conn:
            raise ConnectionError("No client connected. Call start_server first.")

        print("[SERVER] Starting action stream...")

        try:
            while True:
                # Generate a new action distribution from the simulator
                action_stream = self.simulator.run()

                # Send each frame (list of actions) in the distribution
                for action_list in action_stream:
                    # print("action_list: ", action_list) #debug
                    # Convert the action list to JSON and encode
                    data = json.dumps(action_list).encode('utf-8')

                    # Send the JSON followed by a newline delimiter
                    self.client_conn.sendall(data + b'\n')

                    # Wait according to frames_per_second
                    time.sleep(1 / self.simulator.frames_per_second)

                # If not in continuous mode, stop after one task
                if not self.continuous_mode:
                    print("[SERVER] Finished single task stream.")
                    break

        except (ConnectionResetError, BrokenPipeError):
            print("[SERVER] Connection lost.")

    # VISUAL OUTPUT
    def display_task_name(self, simulator):
        fig, ax = plt.subplots()

        # Place window on right side
        # Move the window to a specific screen position (e.g., right side)
        manager = plt.get_current_fig_manager()
        try:
            # This works only if using the TkAgg backend
            manager.window.wm_geometry("+100+100")  # "+X+Y" → e.g., 1000px from left, 100px from top

            # Keep window always on top
            manager.window.wm_attributes("-topmost", 1)
        except Exception as e:
            print(f"[WARNING] Could not reposition window: {e}")

        text = ax.text(0.5, 0.5, '', fontsize=16, ha='center', va='center')
        ax.set_axis_off()
        fig.canvas.manager.set_window_title("Current Task")

        # def update(frame):
        #     task_name = simulator.chosen_task_name or 'Waiting...'
        #     text.set_text(f"Task: {task_name}\n ")
        #     return [text]

        def update(frame):
            task_name = simulator.chosen_task_name or 'Waiting...'

            # Show task name + actions (if available)
            if simulator.chosen_task_name and simulator.task_list:
                actions = simulator.task_list.get(simulator.chosen_task_name, [])
                action_text = "\n".join(actions[:15])  # Show up to 5 actions (or use full list if you prefer)
                if len(actions) > 15:
                    action_text += "\n..."
                text.set_text(f"Task: {task_name}\nActions:\n{action_text}")
            else:
                text.set_text(f"Task: {task_name}\nActions:\n...")

            return [text]

        ani = animation.FuncAnimation(fig, update, interval=500, blit=True)
        plt.tight_layout()
        plt.show()

    def start_live_plot(self, simulator):
        # Start the live plot in a separate thread
        plot_thread = threading.Thread(target=self.display_task_name, args=(simulator,), daemon=True)
        plot_thread.start()

if __name__ == "__main__":
    # Instantiate with parameters
    # - no_of_false_actions=2 => we want noise inserted
    # - overlap=10 and noise_probability=10
    manager = TaskDistributionManager(
        task_list_dir="../task_lists",
        json_name="Task_list_1.json",
        no_of_false_actions=0,
        no_of_none_actions=0,
        overlap=0, # normally 10
        noise_probability=0, # normally 10
        normalized=True,
        sequence_randomized=False,
        debugging_enabled=True,  # Set to True for debugging
        create_repeaters_enabled=True,  # True to enable repeaters
        add_jitters_to_created_repeaters=True,  # True to enable jitters
        frames_per_second=2,  # Set to 30 FPS to mimick the video stream
        time_per_actions=2,  # To simulate the time taken for each action being done
        randomize_time_per_actions_range=1  # Randomize the time taken for each action, example: 5 is +-5 seconds, 0 is no randomization
    )



    # Run the process, printing each step with a small delay
    result_distribution = manager.run(print_steps=True, delay=0)
    # Run the process, printing each step with a small delay
    # result_distribution = manager.run(print_steps=True, delay=0) # Example Runs the next task in the list

    """
    Below is only for testing purposes.
    """
    # dist_pro = manager.distribution_prob
    # for sub_task in range(len(dist_pro)):
    #     print(f"- {dist_pro[sub_task]}")
    #     time.sleep(0.5)


    # result_distribution is now either distribution_prob or distribution_prob_w_noise,
    # depending on the no_of_false_actions value.
    # print("\nFinal distribution returned by run():")
    # print(result_distribution)

    """
    Testing the sockets, must run class_Task_List_Generator_V5_CLIENT.py too to see the output
    """
    simulator = TaskDistributionManager(
        task_list_dir="../task_lists",
        json_name="Task_list_1.json",
        no_of_false_actions=4, # False actions to insert into the data stream
        no_of_none_actions=4, # None actions to insert into the ddata stream
        overlap=0, # normally 10
        noise_probability=0, # normally 10
        normalized=True, # True to normalize the probabilities
        sequence_randomized=False, # True to randomize the sequence of tasks
        debugging_enabled=True,  # Set to True for debugging
        create_repeaters_enabled=True,  # True to enable repeaters
        add_jitters_to_created_repeaters=True,  # True to enable jitters
        frames_per_second=15,  # Set to 30 FPS to mimick the video stream
        time_per_actions=5,  # To simulate the time taken for each action being done
        randomize_time_per_actions_range=5,  # Randomize the time taken for each action
        )

    server = TaskDistributionServer(simulator, continuous_mode=True) # continuous_mode=True to loop through all tasks
    server.start_server()
    server.stream_actions()

