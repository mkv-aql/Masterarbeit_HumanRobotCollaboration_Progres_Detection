__author__ = 'mkv-aql'
import json
import random
import time

# print random number between 0 and 50
print(random.randint(0, 50))

#len(task_list["Task list for the observer"]) # len of the dictionary

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

#check the type of task_list
print(f'task_list type: {type(task_list)}')

# print(task_list['Task list for the observer'])

# print the first list of Task list for the observer
# for task in task_list["Task list for the observer"]:
#     print(task)
#     break

observer_task_list = task_list["Task list for the observer"]
random_task_name = random.choice(list(observer_task_list.keys()))
random_task_sub_list = observer_task_list[random_task_name]

print(f"Task Name: {random_task_name}")
print("Sub-List of Task:")
for sub_task in random_task_sub_list:
    print(f"- {sub_task}")
    time.sleep(3)

