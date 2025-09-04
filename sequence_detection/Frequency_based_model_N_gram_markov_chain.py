__author__ = 'mkv-aql'
from collections import defaultdict
import class_gather_sequences as gs
import json

task_lists_dir = '../task_lists'

with open(f'{task_lists_dir}\\Task_list_1.json', 'r') as f:
    task_list = json.load(f)


# Training data (input-output pairs)
training_data = [
    (["Reach"], "Grasp"),
    (["Grasp"], "Move"),
    (["Reach", "Grasp"], "Move"),
    # add more here
]

training_data = gs.extract_sub_sequences(gs.gather_sequences(task_list), 2)

print(training_data)

# Build transition counts
transition_counts = defaultdict(lambda: defaultdict(int))
for input_action, output_action in training_data:
    transition_counts[input_action][output_action] += 1

# print(transition_counts)

# Compute probabilities
transition_probs = defaultdict(dict)
for input_action, outputs in transition_counts.items():
    total = sum(outputs.values())
    for output_action, count in outputs.items():
        transition_probs[input_action][output_action] = count / total

# Predict next action and its probability
def predict_next_action(input_action):
    possible_actions = transition_probs.get(input_action, {})
    if not possible_actions:
        return None, 0.0  # Handle unseen actions
    # Get action with highest probability
    most_likely_action, prob = max(possible_actions.items(), key=lambda x: x[1])
    return most_likely_action, prob

# Example usage
current_action = "Grasp"
current_action = "Position"
# current_action = ["Move","Position"] # Not working yet
next_action, probability = predict_next_action(current_action)
print(f"Input: '{current_action}' -> Predicted next action: '{next_action}' (Probability: {probability:.2f})")

