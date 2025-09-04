__author__ = 'mkv-aql'
from collections import defaultdict

# Example training data
sequences = [
    ["Reach", "Grasp", "Move", "Position", "Move", "Release"],
    # Add more sequences here
]

# Build transition matrix
transition_counts = defaultdict(lambda: defaultdict(int))
for seq in sequences:
    for i in range(len(seq) - 1):
        current = seq[i]
        next_action = seq[i + 1]
        transition_counts[current][next_action] += 1

# Convert counts to probabilities
transition_probs = defaultdict(dict)
for current, next_actions in transition_counts.items():
    total = sum(next_actions.values())
    for action, count in next_actions.items():
        transition_probs[current][action] = count / total

# Predict next action
def predict_next_action(current_action):
    return max(transition_probs.get(current_action, {}).items(), key=lambda x: x[1], default=(None, 0))[0]

# Example usage
print(predict_next_action("Reach"))  # Output: "Grasp"
print(predict_next_action("Move"))
print(predict_next_action("Position"))