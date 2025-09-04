__author__ = 'mkv-aql'

import json
import random
import time
import queue
# must include ProgressDetection.Task_List_Generator. else can't find module from nested folder
from ProgressDetection.Task_List_Generator.probability.apply_probabilty import apply_prob
from ProgressDetection.Task_List_Generator.modify_dictionary.insert_into_dictionary import insert_at_random_position
from ProgressDetection.Task_List_Generator.probability.pick_random_element_from_list import \
    pick_random_element_from_list, pick_from_start_element_of_list
from ProgressDetection.Task_List_Generator.probability.apply_normalize import normalize_list


class TaskDistributionManager:
    """
    This class encapsulates all the logic for:
      1) Loading a task list from a JSON file
      2) Gathering all unique actions
      3) Generating 'true' actions (high probability) and 'noise' actions (low probability)
      4) Creating a distribution of probabilities
      5) Optionally inserting noise actions into that distribution

    If no_of_false_actions is 0, run() returns the distribution without extra noise.
    Otherwise, run() returns a distribution with noise inserted.
    """

    def __init__(self, task_list_dir, json_name,
                 no_of_false_actions=0,
                 overlap=0,
                 noise_probability=0,
                 normalized=False,
                 sequence_randomized=False,
                 debugging_enabled=False):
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
        self.overlap = overlap
        self.noise_probability = noise_probability
        self.normalized = normalized
        self.sequence_randomized = sequence_randomized
        self.show_debugging = debugging_enabled

        # initialize step for sequence_randomized=False
        self.step = 0

        # Loaded data
        self.task_list = None
        self.action_names = []

        # Internal results
        self.chosen_task_name = None
        self.action_prob_true = []
        self.action_prob_noise = []
        self.distribution_prob = []
        self.distribution_prob_w_noise = []

        # Immediately load and prepare data
        self._load_task_list()
        self._prepare_action_names()

    def _load_task_list(self):
        """Load the task list from the specified JSON file into self.task_list."""
        # json_path = f"{self.task_list_dir}\\{self.json_name}"
        json_path = f"{self.json_name}"
        with open(json_path, 'r') as f:
            data = json.load(f)
        self.task_list = data["Task list for the observer"]

    def _prepare_action_names(self):
        """Collect all unique action names from the entire task list."""
        action_set = set()
        for task_name in self.task_list:
            for sub_task in self.task_list[task_name]:
                action_set.add(sub_task)
        self.action_names = list(action_set)

    def _get_action_prob_noise(self):
        """
        Create a list of false actions with probability 'low'.
        Format: [[action_name, probability_value], ...]
        """
        self.action_prob_noise = []
        for name in self.action_names:
            self.action_prob_noise.append([name, apply_prob(priority='low',
                                                            overlap=self.overlap,
                                                            noise_probability=self.noise_probability)])

        # if self.normalized:
        #     self.action_prob_noise = normalize_list(self.action_prob_noise)

    def _get_random_task_true_actions(self):
        """
        If sequence_randomized is True, pick a random task and create a list of true actions (probability 'high').

        If sequence_randomized is False, pick the first task and create a list of true actions (probability 'high').
        """
        if self.sequence_randomized:
            self.chosen_task_name = pick_random_element_from_list(list(self.task_list.keys()))
            if self.show_debugging:
                print("\n[DEBUGGING] DEBUGGING ENABLED ...........................")  # Debugging
                print(f"[DEBUGGING] Sequence Type: RANDOM")  # Debugging
                print(f"[DEBUGGING] chosen_task_name = {self.chosen_task_name}\n")  # Debugging
        else:
            self.chosen_task_name = pick_from_start_element_of_list(list(self.task_list.keys()), step=self.step)
            self.step += 1
            if self.show_debugging:
                print("\n[DEBUGGING] DEBUGGING ENABLED ............................")  # Debugging
                print("[DEBUGGING] Sequence Type: NORMAL") # Debugging
                print(f"[DEBUGGING] chosen_task_name = {self.chosen_task_name}\n") # Debugging

        chosen_sub_tasks = self.task_list[self.chosen_task_name]
        self.action_prob_true = []

        for action in chosen_sub_tasks:
            self.action_prob_true.append([action, apply_prob(priority='high',
                                                             overlap=self.overlap,
                                                             noise_probability=self.noise_probability)])

        # if self.normalized:
        #     self.action_prob_true = normalize_list(self.action_prob_noise)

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
                self.distribution_prob[i] = normalize_list(self.distribution_prob[i])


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
            self.distribution_prob_w_noise = insert_at_random_position(self.distribution_prob_w_noise,
                                                                       action_names_prob)

        if self.normalized:
            for i in range(len(self.distribution_prob_w_noise)):
                self.distribution_prob_w_noise[i] = normalize_list(self.distribution_prob_w_noise[i])

    def _get_action_names_with_probability_and_overlap(self):
        """
        Create a list of actions with probability 'low', using overlap and noise_probability settings.
        """
        action_names_prob = []
        for name in self.action_names:
            action_names_prob.append([name, apply_prob(priority='low',
                                                       overlap=self.overlap,
                                                       noise_probability=self.noise_probability)])
        return action_names_prob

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
        # 1) Generate noise actions
        self._get_action_prob_noise()

        # 2) Pick a random task and build the 'true' actions
        self._get_random_task_true_actions()

        # 3) Create the distribution of probabilities (base)
        self._create_distribution_prob()

        # 4) If the user wants noise, insert noise actions
        if self.no_of_false_actions > 0:
            self._insert_false_actions_into_distribution_prob()
            final_distribution = self.distribution_prob_w_noise
        else:
            final_distribution = self.distribution_prob

        if print_steps:
            self._print_results(final_distribution, delay)


        return final_distribution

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
            time.sleep(delay)


# ----------------------------------------------------------------
# Example usage
# ----------------------------------------------------------------
if __name__ == "__main__":
    # Instantiate with parameters
    # - no_of_false_actions=2 => we want noise inserted
    # - overlap=10 and noise_probability=10
    manager = TaskDistributionManager(
        task_list_dir="../task_lists",
        json_name="Task_list_1.json",
        no_of_false_actions=4,
        overlap=10,
        noise_probability=10,
        normalized=True,
        sequence_randomized=False
    )


    # Run the process, printing each step with a small delay
    result_distribution = manager.run(print_steps=True, delay=0.5)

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
