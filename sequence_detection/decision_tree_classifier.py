__author__ = 'mkv-aql'
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder
import json
import class_gather_sequences as gs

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
# Training data
inputs = [pair[0] for pair in training_data]  # ["Reach", "Grasp", ...]
outputs = [pair[1] for pair in training_data]  # ["Grasp", "Move", ...]

# Encode actions to integers
encoder = LabelEncoder()
encoder.fit(inputs + outputs)  # Combine all actions to ensure all are encoded

# Convert to numerical data
X = encoder.transform(inputs).reshape(-1, 1)  # Reshape for sklearn
y = encoder.transform(outputs)

# Train model
model = DecisionTreeClassifier()
model.fit(X, y)

# Predict with probability
def predict_next_action(input_action):
    encoded_input = encoder.transform([input_action]).reshape(1, -1)
    proba = model.predict_proba(encoded_input)[0]
    most_likely_idx = proba.argmax()
    most_likely_action = encoder.inverse_transform([most_likely_idx])[0]
    return most_likely_action, proba[most_likely_idx]

# Example usage
current_action = "Grasp"
next_action, probability = predict_next_action(current_action)
print(f"Input: '{current_action}' → Predicted next action: '{next_action}' (Probability: {probability:.2f})")