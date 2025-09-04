__author__ = 'mkv-aql'
import json
import random
import time
from probability.apply_probabilty import apply_prob
from modify_dictionary.insert_into_dictionary import insert_at_random_position
from probability.pick_random_element_from_list import pick_random_element_from_list


# print random number between 0 and 50
# print(random.randint(0, 50))

task_lists_dir = '../task_lists'
json_name = 'Task_list_1.json'

def get_json_data(task_list_dir, json_name):
    """
    Load the task list from the specified JSON file.
    """
    with open(f'{task_list_dir}\\{json_name}', 'r') as f:
        task_list = json.load(f)
    return task_list

def get_action_names(task_list):
    """
    Build a list of all unique action names across the entire task list.
    """
    action_names = []
    for task in task_list["Task list for the observer"]:
        #get all list in task
        for sub_task in task_list["Task list for the observer"][task]:
            action_names.append(sub_task)

    action_names = list(dict.fromkeys(action_names)) # remove duplicates in action_names
    return action_names




# dictionary of action names and their probabilities
# Can't use dict because it can't have duplicate keys
# action_prob_noise = [] # list of false action names with probability 'low'
# action_prob_true = [] # list of true action names with probability 'high'
# action_names_prob = [] # list of action names with probability 'low'



def get_action_prob_noise(action_names):
    """
    Create a list of false actions with probability 'low'
    """
    action_prob_noise = []

    for action in range(len(action_names)):
        temp_list = [action_names[action], apply_prob(priority='low')]
        action_prob_noise.append(temp_list)


    return action_prob_noise

# print(f'action noises: \n{action_prob_noise} - Type: {type(action_prob_noise)}')

def get_action_prob_true(task_list):
    """
    Create a list of true actions with probability 'high'
    """
    action_prob_true = []

    observer_task_list = task_list["Task list for the observer"]
    random_task_name = random.choice(list(observer_task_list.keys()))
    random_task_sub_list = observer_task_list[random_task_name]

    for action in range(len(random_task_sub_list)):
        temp_list = [random_task_sub_list[action], apply_prob(priority='high')]
        action_prob_true.append(temp_list)

    return random_task_name, action_prob_true

def get_action_names_with_probability_and_overlap(action_names, overlap = 0, noise_probability = 0):
    """
    Create a list of actions with probability 'low'
    """
    action_names_prob = []

    for action in range(len(action_names)):
        temp_list_action_names_with_probability = [action_names[action], apply_prob(priority='low', overlap = overlap, noise_probability = noise_probability)]
        action_names_prob.append(temp_list_action_names_with_probability)

    return action_names_prob

def insert_noise_into_true_actions(action_prob_true, action_prob_noise):
    """
    Insert noise actions into the list of true actions
    """
    chosen_noise = pick_random_element_from_list(action_prob_noise)
    action_prob_true_w_noise = insert_at_random_position(action_prob_true, chosen_noise)

    return action_prob_true_w_noise

def create_distribution_prob(action_prob_true, overlap = 0, noise_probability = 0):
    """
    Create a distribution of probabilities for the chosen action
    """
    distribution_prob = []

    for action_1 in action_prob_true:
        temp_list = get_action_names_with_probability_and_overlap(action_names, overlap=overlap, noise_probability=noise_probability)
        for action_2 in temp_list:
            if action_2[0] == action_1[0]:
                # replace matching with action_1
                temp_list.remove(action_2)
                temp_list.append(action_1)

        distribution_prob.append(temp_list)

    return distribution_prob

def insert_false_actions_into_distribution_prob(action_names, distribution_prob, no_of_false_actions = 1, overlap = 0, noise_probability = 0):
    """
    Insert false actions into the distribution of probabilities
    """
    distribution_prob_w_noise = distribution_prob
    for i in range(no_of_false_actions):
        action_names_prob = get_action_names_with_probability_and_overlap(action_names, overlap=overlap, noise_probability=noise_probability)

        # chosen_noise = pick_random_element_from_list(action_names_prob)
        distribution_prob_w_noise = insert_at_random_position(distribution_prob_w_noise, action_names_prob)

    return distribution_prob_w_noise


# ACTION NAMES
task_list = get_json_data(task_lists_dir, json_name)
action_names = get_action_names(task_list)
print(f'action name: {action_names}\n')

# ACTION NOISES
action_prob_noise = get_action_prob_noise(action_names)
print(f'action noises: \n{action_prob_noise} - Type: {type(action_prob_noise)}\n')

# ACTION NAMES WITH PROBABILITY 'LOW'
action_names_prob = get_action_names_with_probability_and_overlap(action_names, overlap=10, noise_probability=10)
print(f'action names with probability: \n{action_names_prob} - Type: {type(action_names_prob)} \n')

print(f'______________________________________________________________________________________\n\n')

# CHOSEN ACTION TRUE
chosen_action, action_prob_true = get_action_prob_true(task_list)
print(f'chosen true action: {chosen_action}')
print(f'action true: \n{action_prob_true} - Type: {type(action_prob_true)}\n')

# ACTION TRUE WITH NOISE
action_prob_true_w_noise = insert_noise_into_true_actions(action_prob_true, action_prob_noise)
print(f'action true with noise: \n{action_prob_true_w_noise} - Type: {type(action_prob_true_w_noise)}\n')

# DISTRIBUTION OF PROBABILITIES
distribution_prob = create_distribution_prob(action_prob_true, overlap=10, noise_probability=10)
#print(f'distribution of probabilities: {chosen_action} \n{distribution_prob} - Type: {type(distribution_prob)}\n')

print("Detected Task distribution probability:")
for sub_task in range(len(distribution_prob)):
    print(f"- {distribution_prob[sub_task]}")
    time.sleep(0.5)

# DISTRIBUTION OF PROBABILITIES WITH NOISE
distribution_prob_w_noise = insert_false_actions_into_distribution_prob(action_names, distribution_prob, no_of_false_actions=2, overlap=10, noise_probability=10)
print("\nDetected Task distribution probability with noise:")
for sub_task in range(len(distribution_prob_w_noise)):
    print(f"- {distribution_prob_w_noise[sub_task]}")
    time.sleep(0.5)

