__author__ = 'mkv-aql'
import json

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)

sequences = []

# Loop through the task list for the observer task_list['Task list for the observer'], and print the task names and their corresponding sub-tasks
for task_name, sub_tasks in task_list['Task list for the observer'].items():
    # print(f'Task Name: {task_name}')
    # print('Sub-Tasks:')
    temp_list = []
    for sub_task in sub_tasks:
        # print(f'- {sub_task}')
        temp_list.append(sub_task)
    sequences.append(temp_list)
    # print()

print(sequences)


# Use sliding window to extract sub-sequences
def sliding_window(seq, window_size):
    for i in range(len(seq) - window_size + 1):
        yield seq[i:i + window_size]

# Extract sub-sequences of length 2
sub_sequences = []

for seq in sequences:
    sub_sequences.extend(sliding_window(seq, 2))

print(sub_sequences) # Output: [['Reach', 'Grasp'], ['Grasp', 'Move'], ['Move', 'Position'], ['Position', 'Move'], ['Move', 'Release']]