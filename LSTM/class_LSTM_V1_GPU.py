__author__ = 'mkv-aql'

import json
import pickle

import torch
import torch.nn as nn
from sklearn.preprocessing import LabelEncoder
from torch.nn.utils.rnn import pad_sequence
import torch.optim as optim
import torch.nn.functional as F
from datetime import datetime
import matplotlib.pyplot as plt

# LSTM model for sequence classification
class ActionSequenceLSTM(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super(ActionSequenceLSTM, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)  # LSTM layer
        self.fc = nn.Linear(hidden_size, num_classes)  # Fully connected output layer

    def forward(self, x):
        out, _ = self.lstm(x)            # Run LSTM on input
        out = out[:, -1, :]              # Take output of last time step
        out = self.fc(out)               # Map to class logits
        return out

    # def forward(self, x):
    #     out, _ = self.lstm(x)            # Run LSTM on input
    #     out = out[:, -1, :]              # Take output of last time step
    #     out = self.fc(out)               # Map to class logits
    #     return out

# Task classifier wrapper to manage data, training, prediction
class TaskClassifier:
    def __init__(self, task_sequences, primitive_actions, hidden_size=32, show_debug=False):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.task_sequences = task_sequences
        self.primitive_actions = primitive_actions
        self.hidden_size = hidden_size
        self._prepare_encoders()        # Label encoders for actions/tasks
        self._prepare_data()            # Transform sequences into tensors
        self._init_model()              # Initialize LSTM model, loss, optimizer
        self.show_debug = show_debug   # Debug flag

    # def _prepare_encoders(self):
    #     self.task_label_map = {task: idx for idx, task in enumerate(self.task_sequences)}  # Map task names to class index
    #     self.reverse_task_map = {v: k for k, v in self.task_label_map.items()}              # Reverse map for prediction
    #     self.action_encoder = LabelEncoder()                                                # Encoder for primitive actions
    #     self.action_encoder.fit(self.primitive_actions)

    def _prepare_encoders(self):
        self.task_label_map = {task: idx for idx, task in enumerate(self.task_sequences)}  # Map task names to class index
        self.reverse_task_map = {v: k for k, v in self.task_label_map.items()}              # Reverse map for prediction
        self.action_encoder = LabelEncoder()                                                # Encoder for primitive actions
        self.action_encoder.fit(self.primitive_actions)

    def _prepare_data(self):
        X, y = [], []
        for task, actions in self.task_sequences.items():
            encoded = self.action_encoder.transform(actions)          # Encode each action to a number
            tensor_seq = torch.tensor(encoded, dtype=torch.float32).unsqueeze(-1)  # Convert to tensor (seq_len, 1)
            X.append(tensor_seq)
            y.append(torch.tensor(self.task_label_map[task], dtype=torch.long))   # Get task label
        self.X_padded = pad_sequence(X, batch_first=True)  # Pad sequences to same length
        self.X_padded = self.X_padded.to(self.device)      # Move to GPU if available
        self.y_tensor = torch.stack(y)                    # Stack labels into tensor using CPU
        self.y_tensor = torch.stack(y).to(self.device)     # Stack labels into tensor using GPU

    def _init_model(self):
        input_size = 1
        output_size = len(self.task_label_map)               # Number of task classes
        #self.model = ActionSequenceLSTM(input_size, self.hidden_size, output_size) # Initialize LSTM model with CPU
        self.model = ActionSequenceLSTM(input_size, self.hidden_size, output_size).to(self.device) # Initialize LSTM model with GPU
        self.criterion = nn.CrossEntropyLoss()               # Classification loss
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)

    # def train(self, epochs=50):
    #     for epoch in range(epochs):
    #         self.model.train()
    #         outputs = self.model(self.X_padded)              # Forward pass
    #         loss = self.criterion(outputs, self.y_tensor)    # Compute loss
    #         self.optimizer.zero_grad()                       # Zero gradients
    #         loss.backward()                                  # Backpropagation
    #         self.optimizer.step()                            # Update weights
    #
    #         # Print loss every 10 epochs
    #         if epoch % 10 == 0 or epoch == epochs - 1:
    #             print(f"Epoch {epoch}, Loss: {loss.item():.4f}")

    def train(self, epochs=50):
        self.loss_history = []  # Track loss for plotting
        for epoch in range(epochs):
            self.model.train()
            outputs = self.model(self.X_padded)  # Forward pass
            loss = self.criterion(outputs, self.y_tensor)  # Compute loss
            self.optimizer.zero_grad()  # Zero gradients
            loss.backward()  # Backpropagation
            self.optimizer.step()  # Update weights

            self.loss_history.append(loss.item())  # Record loss

            # Print loss every 10 epochs
            if epoch % 10 == 0 or epoch == epochs - 1:
                print(f"Epoch {epoch}, Loss: {loss.item():.4f}")

        # Plot loss after training
        plt.figure(figsize=(8, 4))
        plt.plot(self.loss_history, label='Training Loss')
        plt.xlabel("Epoch")
        plt.ylabel("Loss")
        plt.title("Training Loss over Epochs")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def predict(self, sequence):
        if self.show_debug:
            print(f'Predicting for sequence: {sequence}') # Debug
        self.model.eval()
        self.model.to(self.device) # Move model to GPU if available
        encoded = self.action_encoder.transform(sequence)
        #input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1) # CPU
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device) # Move to GPU if available

        with torch.no_grad():
            output = self.model(input_tensor)  # Raw logits
            probabilities = F.softmax(output, dim=1)  # Convert to probabilities
            predicted_idx = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0, predicted_idx].item()  # Confidence of top prediction

        predicted_task = self.reverse_task_map[predicted_idx]
        return predicted_task, confidence                              # Map back to task name

    def predict_with_filter(self, sequence, allowed_tasks=None, min_confidence=0.0):
        if self.show_debug:
            print(f'Predicting for sequence (filtered): {sequence}')  # Debug



        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)  # Raw model output (logits)
            probabilities = F.softmax(output, dim=1).squeeze()  # Convert to probability distribution

            if allowed_tasks is not None:
                if self.show_debug:
                    print(f'Allowed tasks: {allowed_tasks}')  # Debug

                # Map allowed task names to class indices (skip unknown tasks)
                allowed_indices = [self.task_label_map[t] for t in allowed_tasks if t in self.task_label_map]

                if not allowed_indices:
                    if self.show_debug:
                        print(f"No valid allowed tasks found in model's label map.")  # Debug
                    return None, 0.0  # No valid task to consider

                # Create a masked tensor where only allowed tasks retain their scores
                mask = torch.full_like(probabilities, float('-inf'))
                for i in allowed_indices:
                    mask[i] = probabilities[i]

                masked_probs = F.softmax(mask, dim=0)  # Renormalize

                # Show the confidence scores for allowed tasks
                if not self.show_debug:
                    print("Confidence scores for allowed tasks:")
                    for idx in allowed_indices:
                        task_name = self.reverse_task_map[idx]
                        conf = masked_probs[idx].item()
                        print(f"  {task_name}: {conf:.2f}")

                predicted_idx = torch.argmax(masked_probs).item()
                confidence = masked_probs[predicted_idx].item()
            else:
                predicted_idx = torch.argmax(probabilities).item()
                confidence = probabilities[predicted_idx].item()

        if confidence < min_confidence:
            if self.show_debug:
                print(f'Prediction below confidence threshold ({confidence:.2f} < {min_confidence})')  # Debug
            return None, confidence

        predicted_task = self.reverse_task_map[predicted_idx]
        return predicted_task, confidence

    def predict_with_filter_and_confidence_boost(self, sequence, allowed_tasks=None, min_confidence=0.0, boosts=None):
        if self.show_debug:
            print(f'Predicting for sequence (filtered + boost): {sequence}')  # Debug

        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)  # Raw logits
            probabilities = F.softmax(output, dim=1).squeeze()  # Probabilities

            if allowed_tasks is not None:
                if self.show_debug:
                    print(f'Allowed tasks: {allowed_tasks}')  # Debug

                # Filter allowed task indices
                allowed_indices = [self.task_label_map[t] for t in allowed_tasks if t in self.task_label_map]

                if not allowed_indices:
                    if self.show_debug:
                        print(f"No valid allowed tasks found in model's label map.")  # Debug
                    return None, 0.0

                # Mask non-allowed tasks
                mask = torch.full_like(probabilities, float('-inf'))
                for i in allowed_indices:
                    mask[i] = probabilities[i]

                masked_probs = F.softmax(mask, dim=0)  # Normalize among allowed only

                # Apply external boosts (voting, sensors, etc.)
                if boosts is not None:
                    for task_name, factor in boosts.items():
                        if task_name in self.task_label_map:
                            idx = self.task_label_map[task_name]
                            if idx in allowed_indices:
                                masked_probs[idx] *= factor  # Boost the score

                    masked_probs = masked_probs / masked_probs.sum()  # Re-normalize

                if not self.show_debug:
                    print("Adjusted confidence scores for allowed tasks:")
                    for idx in allowed_indices:
                        task_name = self.reverse_task_map[idx]
                        conf = masked_probs[idx].item()
                        print(f"  {task_name}: {conf:.2f}")

                predicted_idx = torch.argmax(masked_probs).item()
                confidence = masked_probs[predicted_idx].item()
            else:
                predicted_idx = torch.argmax(probabilities).item()
                confidence = probabilities[predicted_idx].item()

        # Threshold check
        if confidence < min_confidence:
            if self.show_debug:
                print(f'Prediction below confidence threshold ({confidence:.2f} < {min_confidence})')  # Debug
            return None, confidence

        predicted_task = self.reverse_task_map[predicted_idx]
        return predicted_task, confidence

    def print_all_task_confidences(self, sequence):
        """Utility to print the model's confidence for every known task."""
        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = F.softmax(output, dim=1).squeeze()  # Convert logits to probabilities

        print("Confidence scores for all tasks:")
        for idx in range(len(probabilities)):
            task_name = self.reverse_task_map[idx]
            conf = probabilities[idx].item()
            print(f"  {task_name}: {conf:.5f}")

    def save_model(self, path_prefix="model"):
        # Save model weights
        torch.save(self.model.state_dict(), f"{path_prefix}_weights.pt")
        # Save encoders and mappings
        with open(f"{path_prefix}_meta.pkl", "wb") as f:
            pickle.dump({
                "primitive_actions": self.primitive_actions,
                "task_label_map": self.task_label_map,
                "reverse_task_map": self.reverse_task_map,
                "action_encoder": self.action_encoder,
                "hidden_size": self.hidden_size
            }, f)
        print(f"Model and metadata saved to '{path_prefix}_weights.pt' and '{path_prefix}_meta.pkl'.")

    @classmethod
    def load_model(cls, path_prefix="model"):
        # Load metadata
        with open(f"{path_prefix}_meta.pkl", "rb") as f:
            data = pickle.load(f)

        # Create dummy task_sequences (won't be used after loading)
        dummy_tasks = {k: [] for k in data["task_label_map"].keys()}

        # Init instance
        instance = cls(dummy_tasks, data["primitive_actions"], hidden_size=data["hidden_size"])
        instance.task_label_map = data["task_label_map"]
        instance.reverse_task_map = data["reverse_task_map"]
        instance.action_encoder = data["action_encoder"]

        # Rebuild and load model
        input_size = 1
        num_classes = len(instance.task_label_map)
        instance.model = ActionSequenceLSTM(input_size, instance.hidden_size, num_classes)
        instance.model.load_state_dict(torch.load(f"{path_prefix}_weights.pt"))
        instance.model.to(instance.device)  # Move model to GPU if available
        instance.model.eval()
        print(f"Model loaded from '{path_prefix}_weights.pt' and metadata from '{path_prefix}_meta.pkl'.")
        return instance


if __name__ == "__main__":
    # Predefined labeled task sequences
    task_list_and_sequence = {
        "Measure diameter": ["Reach", "Grasp", "Move", "Position", "Position", "Position", "Move", "Release"],
        'Screw hand 1': ["Reach", "Grasp", "Move", "Position", "Apply Pressure"],
        "Screw allen": ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"]
    }

    # Load task list and sequences from JSON file
    with open(f'Task_list_1.json', 'r') as f:
        task_list_and_sequence = json.load(f)
    task_list_and_sequence = task_list_and_sequence["Task list for the observer"]

    # Possible primitive actions
    primitive_actions = ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Release"]

    # Create classifier instance and train
    clf = TaskClassifier(task_list_and_sequence, primitive_actions) # clf = model
    clf.train(epochs=2000)
    # Save the model
    clf.save_model("LSTM_model")  # Save model weights and metadata


    # Load the saved model
    model_path = f'LSTM_model'
    # Use GPU if available
    # device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    # model = TaskClassifier().to(device)

    model = TaskClassifier.load_model(model_path) # loaded clf
    # model.eval()  # Set model to evaluation mode
    print("Model loaded successfully!")

    # Predict task for a new input sequence
    test_seq = ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"]
    prediction, confidence = clf.predict(test_seq) # Using the recently trained model
    print(f"Predicted task: {prediction}, Confidence: {confidence:.4f}")

    # Predict task for a new input sequence
    test_seq = ["Reach", "Grasp", "Move", "Position"]
    prediction, confidence = model.predict(test_seq) # Using the loaded model
    print(f"Predicted task: {prediction}, Confidence: {confidence:.4f}")

    # Predict task for a new input sequence
    print('Using "Unscrew auto screwdriver" ')
    test_seq = ["Reach","Grasp","Move","Position","Apply Pressure","Move","Release"]
    prediction, confidence = model.predict(test_seq)  # Using the loaded model
    print(f"Predicted task: {prediction}, Confidence: {confidence:.4f}")



