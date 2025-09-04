__author__ = 'mkv-aql'
import numpy as np
from hmmlearn import hmm
from sklearn.preprocessing import LabelEncoder

# Your primitive action sequences (flattened for now)
observations = [
    'Release', 'Grasp', 'Grasp', 'Apply Pressure', 'Grasp', 'Grasp', 'Release',
    'Grasp', 'Release', 'Grasp', 'Apply Pressure', #...
]

# The mapping of tasks to sequences
task_to_action_sequences = {
    "Measure diameter": ["Reach", "Grasp", "Move", "Position", "Position", "Position", "Move", "Release"],
    "Screw hand 1": ["Reach", "Grasp", "Move", "Position", "Apply Pressure"],
    "Screw allen": ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"],
    # ... add more
}

# Create a label encoder for actions
action_encoder = LabelEncoder()
all_actions = list(set(observations + [a for seq in task_to_action_sequences.values() for a in seq]))
action_encoder.fit(all_actions)

# Encode observations
encoded_observations = action_encoder.transform(observations).reshape(-1, 1)

# Prepare HMM
n_states = len(task_to_action_sequences)  # each task is a hidden state
model = hmm.MultinomialHMM(n_components=n_states, n_iter=100, random_state=42)

# For now, fake training data: just simulate the sequence for each task
X_train = []
lengths = []
for task, actions in task_to_action_sequences.items():
    encoded_seq = action_encoder.transform(actions)
    X_train.extend(encoded_seq)
    lengths.append(len(encoded_seq))

X_train = np.array(X_train).reshape(-1, 1)

# Train HMM
model.fit(X_train, lengths)

# Decode a new observation sequence
logprob, hidden_states = model.decode(encoded_observations, algorithm="viterbi")

# Mapping hidden states back to task names
task_list = list(task_to_action_sequences.keys())

predicted_tasks = [task_list[state] for state in hidden_states]

print(predicted_tasks)
