__author__ = 'mkv-aql'
import numpy as np
from hmmlearn import hmm
from sklearn.preprocessing import LabelEncoder
import json

json_file_path = 'Task_list_1.json'

# Your observed primitive actions (example noisy sequence)
# observations = [
#     'Grasp', 'Grasp', 'Apply Pressure', 'Grasp', 'Release', 'Grasp', 'Apply Pressure'
# ]

# 1. Load your real observations (batch of lists)
batches_of_observations = [['Position', 'Position', 'Position', 'Grasp', 'Position', 'Position', 'Position', 'Position', 'Reach',
                 'Reach', 'Reach', 'Reach', 'Grasp', 'Grasp', 'Move', 'Grasp', 'Move', 'Move', 'Move', 'Move', 'Reach',
                 'Reach', 'Reach', 'Reach'], ['Grasp', 'Grasp', 'Apply Pressure', 'Grasp', 'Position', 'Position',
                                              'Position', 'Position']]

# Flatten observations
flattened_observations = [action for batch in batches_of_observations for action in batch]


# Your task sequences (ideal)
# task_to_action_sequences = {
#     "Measure diameter": ["Reach", "Grasp", "Move", "Position", "Position", "Move", "Release"],
#     "Screw hand 1": ["Reach", "Grasp", "Move", "Position", "Apply Pressure"],
#     "Screw allen": ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"],
# }

# 2. Load your task-to-action sequences from JSON
with open(json_file_path, 'r') as f:
    task_data = json.load(f)

# Gather sequences from the task list
task_to_action_sequences = task_data.get("Task list for the observer", {})

# 3. Label Encoding
action_encoder = LabelEncoder()
all_actions = list(set(flattened_observations + [a for seq in task_to_action_sequences.values() for a in seq]))
action_encoder.fit(all_actions)

encoded_observations = action_encoder.transform(flattened_observations).reshape(-1, 1)

# 4. Prepare HMM training data
X_train = []
lengths = []
for task, actions in task_to_action_sequences.items():
    encoded_seq = action_encoder.transform(actions)
    X_train.extend(encoded_seq)
    lengths.append(len(encoded_seq))

X_train = np.array(X_train).reshape(-1, 1)

# 5. Define HMM
n_states = len(task_to_action_sequences)
model = hmm.MultinomialHMM(n_components=n_states, n_iter=100, random_state=42)

# Stronger Left-Right transition matrix
transmat = np.zeros((n_states, n_states))

for i in range(n_states):
    if i < n_states - 1:
        transmat[i, i] = 0.95  # Stay longer
        transmat[i, i+1] = 0.05  # Move to next
    else:
        transmat[i, i] = 1.0  # Final state stays itself

model.startprob_ = np.array([1.0] + [0.0]*(n_states-1))  # Start at first task
model.transmat_ = transmat

# 6. Train HMM
model.fit(X_train, lengths)

# 7. Predict
logprob, hidden_states = model.decode(encoded_observations, algorithm="viterbi")

# 8. Map to task names
task_list = list(task_to_action_sequences.keys())
predicted_tasks = [task_list[state] for state in hidden_states]

print(predicted_tasks)






