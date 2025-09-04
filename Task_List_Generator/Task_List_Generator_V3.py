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

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

#List of all action names
action_names = []
for task in task_list["Task list for the observer"]:
    #get all list in task
    for sub_task in task_list["Task list for the observer"][task]:
        action_names.append(sub_task)

# Remove duplicates in action_names
action_names = list(dict.fromkeys(action_names))
# print(f'action name: {action_names}')

# dictionary of action names and their probabilities
action_prob_noise = [] # Can't use dict because it can't have duplicate keys
action_prob_true = []

for action in range(len(action_names)):
    temp_list = [action_names[action], apply_prob(priority='low')]
    action_prob_noise.append(temp_list)


# print(f'action noises: \n{action_prob_noise} - Type: {type(action_prob_noise)}')

observer_task_list = task_list["Task list for the observer"]
random_task_name = random.choice(list(observer_task_list.keys()))
random_task_sub_list = observer_task_list[random_task_name]

for action in range(len(random_task_sub_list)):
    temp_list = [random_task_sub_list[action], apply_prob(priority='high')]
    action_prob_true.append(temp_list)

print(f'action true: \n{action_prob_true} - Type: {type(action_prob_true)}')

# randomly pick an action name from the list of action_prob_noise
noise = pick_random_element_from_list(action_prob_noise)
print(f'chosen noise: {noise}')
action_prob_true = insert_at_random_position(action_prob_true, noise)
print(f'action true after mod: \n{action_prob_true} - Type: {type(action_prob_true)}')

print(f"\nTask Name: {random_task_name}")
print("Sub-List of Task:")

for sub_task in range(len(action_prob_true)):
    print(f"- {action_prob_true[sub_task]}")
    time.sleep(3)


