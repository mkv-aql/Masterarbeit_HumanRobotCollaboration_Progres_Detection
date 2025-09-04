__author__ = 'mkv-aql'
import json

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)



def get_task_list(task_list_number=1):
    with open(f'{task_lists_dir}\\Task_list_{task_list_number}.json', 'r') as f:
        task_list = json.load(f)

        return task_list

def gather_sequences(task_list):
    sequences = []

    # Loop through the task list for the observer task_list['Task list for the observer'], and print the task names and their corresponding sub-tasks
    for task_name, sub_tasks in task_list['Task list for the observer'].items():
        temp_list = []
        for sub_task in sub_tasks:
            temp_list.append(sub_task)
        sequences.append(temp_list)

    return sequences

# Use sliding window to extract sub-sequences
def _sliding_window_yield(seq, window_size):
    local_seq = seq
    for i in range(len(seq) - window_size + 1):
        yield seq[i:i + window_size]
        # yield local_seq[i:i + window_size]
        # return seq[i:i + window_size]

def _sliding_window_ret(seq, window_size):
    """Return a list of contiguous sub-sequences (windows) of length window_size from seq."""
    result = []
    for i in range(len(seq) - window_size + 1):
        result.append(seq[i : i + window_size])
    return result

def extract_sub_sequences(sequences, window_size):
    sub_sequences = []
    for seq in sequences:
        sub_sequences.extend(_sliding_window_yield(seq, window_size))
    return sub_sequences

def extract_sub_sequences_with_nested_task(sequences, window_size):
    sub_sequences_with_task = []
    sub_sequences = []
    sub_sequences_temp = []
    for seq in sequences:
        temp_list = []
        sub_sequences.extend(_sliding_window_yield(seq, window_size))
        temp = _sliding_window_ret(seq, window_size)
        sub_sequences_with_task.append(temp)
    return sub_sequences, sub_sequences_with_task

def simple_create(chosen_task_list=1, window_size=2):
    task_list = get_task_list(chosen_task_list)
    sequences = gather_sequences(task_list)
    sub_sequences = extract_sub_sequences(sequences, window_size=window_size)
    sub_sequences, sub_sequences_with_task = extract_sub_sequences_with_nested_task(sequences, window_size=window_size)
    return sub_sequences, sub_sequences_with_task

# Example Usage
if __name__ == "__main__":
    task_list = get_task_list(1) # get task list from file with chosen number
    sequences = gather_sequences(task_list)
    print(sequences)
    sub_sequences = extract_sub_sequences(sequences, 2)
    print(sub_sequences)
    sub_sequences, sub_sequences_with_task = extract_sub_sequences_with_nested_task(sequences, 2)
    print(sub_sequences_with_task)
