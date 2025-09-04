import json
import random
import time
from ProgressDetection.Task_List_Generator.probability.apply_probabilty import apply_prob # Must include ProgressDetection.Task_List_Generator. Else can't find the module from nested directory
from ProgressDetection.Task_List_Generator.modify_dictionary.insert_into_dictionary import insert_at_random_position
from ProgressDetection.Task_List_Generator.probability.pick_random_element_from_list import pick_random_element_from_list


class ObserverTaskManager:
    """
    This class manages reading task JSON files, generating lists of tasks
    with associated probabilities, and inserting random "noise" actions.
    """

    def __init__(self, json_file_path):
        """
        Initialize the ObserverTaskManager with a path to a JSON file.

        :param json_file_path: The path to the task list JSON file.
        """
        self.json_file_path = json_file_path
        self.task_list = None
        self.action_names = []
        self.action_prob_noise = []
        self.action_prob_true = []
        self.random_task_name = None

        # Load the JSON data on initialization
        self._load_json_data()
        # Prepare action names list
        self._prepare_action_names()

    def _load_json_data(self):
        """
        Load the task list from the specified JSON file.
        """
        with open(self.json_file_path, 'r') as f:
            data = json.load(f)
        self.task_list = data["Task list for the observer"]

    def _prepare_action_names(self):
        """
        Build a list of all unique action names across the entire task list.
        """
        action_set = set()
        for task_name in self.task_list:
            sub_tasks = self.task_list[task_name]
            for action in sub_tasks:
                action_set.add(action)
        self.action_names = list(action_set)

    def generate_noise_actions(self):
        """
        Generate a list of actions with 'low' probability (noise actions).
        """
        self.action_prob_noise = []
        for name in self.action_names:
            # Each element: [action_name, probability_value]
            self.action_prob_noise.append([name, apply_prob(priority='low')])

    def choose_random_task_and_true_actions(self):
        """
        Pick a random task from the task list and generate a list of actions
        with 'high' probability (true actions).
        """
        self.random_task_name = random.choice(list(self.task_list.keys()))
        self.action_prob_true = []
        for action in self.task_list[self.random_task_name]:
            self.action_prob_true.append([action, apply_prob(priority='high')])

    def insert_noise_into_true_actions(self):
        """
        Randomly pick one noise action and insert it at a random position
        into the true action list.
        """
        if not self.action_prob_noise:
            raise ValueError("Noise action list is empty. Call generate_noise_actions() first.")
        if not self.action_prob_true:
            raise ValueError("True actions list is empty. Call choose_random_task_and_true_actions() first.")

        noise_action = pick_random_element_from_list(self.action_prob_noise)
        self.action_prob_true = insert_at_random_position(self.action_prob_true, noise_action)

    def display_actions(self, delay=3):
        """
        Print the chosen task name and its associated actions (including noise),
        pausing for `delay` seconds between each.

        :param delay: The time delay (in seconds) between printing each action.
        """
        print(f"\nTask Name: {self.random_task_name}")
        print("Sub-List of Task Actions:")

        # INTEAD OF PRINTING, RETURN THE DATA
        for item in self.action_prob_true:
            print(f"- {item}")
            time.sleep(delay)

    def generate_primitves(self):
        """
        Print the chosen task name and its associated actions (including noise),
        pausing for `delay` seconds between each.

        :param delay: The time delay (in seconds) between printing each action.
        """
        self.generate_noise_actions()
        self.choose_random_task_and_true_actions()
        self.insert_noise_into_true_actions()

        print(f"\nTask Name: {self.random_task_name}")
        # print("Sub-List of Task Actions:")

        # INTEAD OF PRINTING, RETURN THE DATA
        # for item in self.action_prob_true:
        #     print(f"- {item}")
        #     time.sleep(delay)
        return self.action_prob_true


    def run(self):
        """
        High-level method that orchestrates the creation of noise actions,
        chooses a random task with true actions, inserts noise into them,
        and finally displays all actions.
        """
        self.generate_noise_actions()
        self.choose_random_task_and_true_actions()
        self.insert_noise_into_true_actions()
        self.display_actions(delay=3)


# -----------------------------
# Example usage:
# -----------------------------
if __name__ == "__main__":
    # Create an instance of the class with the path to your JSON file

    try:
        manager = ObserverTaskManager(json_file_path="../task_lists/Task_list_1.json")
    except:
        manager = ObserverTaskManager(json_file_path="../../data/Task_list_1.json")

    # Run the entire process (generate noise, pick a random task,

    manager.generate_primitves()
    print(manager.action_prob_true)

    # insert noise action, then display results with a delay)
    manager.run()
