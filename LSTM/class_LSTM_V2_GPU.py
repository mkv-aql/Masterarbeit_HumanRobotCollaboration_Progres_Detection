import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.nn.utils.rnn import pad_sequence
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import pickle

class ActionSequenceLSTM(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super(ActionSequenceLSTM, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        out, _ = self.lstm(x)
        out = out[:, -1, :]
        out = self.fc(out)
        return out

class TaskClassifier:
    def __init__(self, task_sequences, primitive_actions, hidden_size=32, show_debug=False):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.task_sequences = task_sequences
        self.primitive_actions = primitive_actions
        self.hidden_size = hidden_size
        self.show_debug = show_debug
        self._prepare_encoders()
        self._split_data()
        self._init_model()

    def _prepare_encoders(self):
        self.task_label_map = {task: idx for idx, task in enumerate(self.task_sequences)}
        self.reverse_task_map = {v: k for k, v in self.task_label_map.items()}
        self.action_encoder = LabelEncoder()
        self.action_encoder.fit(self.primitive_actions)

    def _split_data(self):
        task_names = list(self.task_sequences.keys())
        train_tasks, val_tasks = train_test_split(task_names, test_size=0.2, random_state=42)
        self.train_data = {task: self.task_sequences[task] for task in train_tasks}
        self.val_data = {task: self.task_sequences[task] for task in val_tasks}
        self._prepare_tensor_data()

    def _prepare_tensor_data(self):
        def encode_data(data_dict):
            X, y = [], []
            for task, actions in data_dict.items():
                encoded = self.action_encoder.transform(actions)
                tensor_seq = torch.tensor(encoded, dtype=torch.float32).unsqueeze(-1)
                X.append(tensor_seq)
                y.append(torch.tensor(self.task_label_map[task], dtype=torch.long))
            X_padded = pad_sequence(X, batch_first=True)
            y_tensor = torch.stack(y)
            return X_padded.to(self.device), y_tensor.to(self.device)

        self.X_train, self.y_train = encode_data(self.train_data)
        self.X_val, self.y_val = encode_data(self.val_data)

    def _init_model(self):
        input_size = 1
        output_size = len(self.task_label_map)
        self.model = ActionSequenceLSTM(input_size, self.hidden_size, output_size).to(self.device)
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)

    def evaluate(self, X_val, y_val):
        self.model.eval()
        with torch.no_grad():
            outputs = self.model(X_val)
            predictions = torch.argmax(outputs, dim=1)
            accuracy = (predictions == y_val).float().mean().item()
        return accuracy

    def train(self, epochs=50):
        self.loss_history = []
        self.val_accuracy = []

        for epoch in range(epochs):
            self.model.train()
            outputs = self.model(self.X_train)
            loss = self.criterion(outputs, self.y_train)
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()

            val_acc = self.evaluate(self.X_val, self.y_val)
            self.loss_history.append(loss.item())
            self.val_accuracy.append(val_acc)

            if epoch % 10 == 0 or epoch == epochs - 1:
                print(f"Epoch {epoch}, Loss: {loss.item():.4f}, Val Acc: {val_acc:.4f}")

        # Plot training loss and validation accuracy
        fig, ax1 = plt.subplots()
        ax1.plot(self.loss_history, label='Training Loss', color='blue')
        ax1.set_xlabel("Epoch")
        ax1.set_ylabel("Loss", color='blue')
        ax1.tick_params(axis='y', labelcolor='blue')

        ax2 = ax1.twinx()
        ax2.plot(self.val_accuracy, label='Validation Accuracy', color='green')
        ax2.set_ylabel("Accuracy", color='green')
        ax2.tick_params(axis='y', labelcolor='green')

        plt.title("Training Loss and Validation Accuracy")
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def predict(self, sequence):
        if self.show_debug:
            print(f'Predicting for sequence: {sequence}')
        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = F.softmax(output, dim=1)
            predicted_idx = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0, predicted_idx].item()

        predicted_task = self.reverse_task_map[predicted_idx]
        return predicted_task, confidence

    def predict_with_filter_and_confidence_boost(self, sequence, allowed_tasks=None, min_confidence=0.0, boosts=None):
        if self.show_debug:
            print(f'Predicting for sequence (filtered + boost): {sequence}')

        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = F.softmax(output, dim=1).squeeze()

            if allowed_tasks is not None:
                allowed_indices = [self.task_label_map[t] for t in allowed_tasks if t in self.task_label_map]
                if not allowed_indices:
                    if self.show_debug:
                        print("No valid allowed tasks found.")
                    return None, 0.0

                # Keep only allowed task logits
                mask = torch.full_like(probabilities, float('-inf'))
                for i in allowed_indices:
                    mask[i] = probabilities[i]
                masked_probs = F.softmax(mask, dim=0)

                # Apply external boost factors
                if boosts is not None:
                    for task_name, factor in boosts.items():
                        if task_name in self.task_label_map:
                            idx = self.task_label_map[task_name]
                            if idx in allowed_indices:
                                masked_probs[idx] *= factor
                    masked_probs = masked_probs / masked_probs.sum()

                if self.show_debug:
                    print("Adjusted confidence scores:")
                    for idx in allowed_indices:
                        print(f"  {self.reverse_task_map[idx]}: {masked_probs[idx].item():.2f}")

                predicted_idx = torch.argmax(masked_probs).item()
                confidence = masked_probs[predicted_idx].item()
            else:
                predicted_idx = torch.argmax(probabilities).item()
                confidence = probabilities[predicted_idx].item()

        if confidence < min_confidence:
            if self.show_debug:
                print(f'Below threshold: {confidence:.2f} < {min_confidence}')
            return None, confidence

        return self.reverse_task_map[predicted_idx], confidence

    def save_model(self, path_prefix="model"):
        torch.save(self.model.state_dict(), f"{path_prefix}_weights.pt")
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
        with open(f"{path_prefix}_meta.pkl", "rb") as f:
            data = pickle.load(f)
        dummy_tasks = {k: [] for k in data["task_label_map"].keys()}
        instance = cls(dummy_tasks, data["primitive_actions"], hidden_size=data["hidden_size"])
        instance.task_label_map = data["task_label_map"]
        instance.reverse_task_map = data["reverse_task_map"]
        instance.action_encoder = data["action_encoder"]
        input_size = 1
        num_classes = len(instance.task_label_map)
        instance.model = ActionSequenceLSTM(input_size, instance.hidden_size, num_classes)
        instance.model.load_state_dict(torch.load(f"{path_prefix}_weights.pt"))
        instance.model.to(instance.device)
        instance.model.eval()
        return instance

    def print_all_task_confidences(self, sequence):
        """Print the model's confidence scores for all known tasks."""
        self.model.eval()
        self.model.to(self.device)
        encoded = self.action_encoder.transform(sequence)
        input_tensor = torch.tensor(encoded, dtype=torch.float32).unsqueeze(0).unsqueeze(-1).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = F.softmax(output, dim=1).squeeze()

        print("Confidence scores for all tasks:")
        for idx in range(len(probabilities)):
            task_name = self.reverse_task_map[idx]
            conf = probabilities[idx].item()
            print(f"  {task_name}: {conf:.4f}")

if __name__ == "__main__":
    import json

    # Example task sequences for training
    task_list_and_sequence = {
        "Measure diameter": ["Reach", "Grasp", "Move", "Position", "Position", "Position", "Move", "Release"],
        "Screw hand 1": ["Reach", "Grasp", "Move", "Position", "Apply Pressure"],
        "Screw allen": ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"]
    }

    # Optional: load from JSON
    with open("Task_list_1.json", "r") as f:
        task_list_and_sequence = json.load(f)["Task list for the observer"]

    primitive_actions = ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Release"]

    # Initialize, train, and save the model
    clf = TaskClassifier(task_list_and_sequence, primitive_actions, show_debug=True)
    # clf.train(epochs=1000) # uncomment to train the model
    # clf.save_model("LSTM_model") # uncomment to save the model

    # Load the model back
    model = TaskClassifier.load_model("LSTM_model")
    print("Model loaded successfully!")

    # Test prediction
    test_seq = ["Reach", "Grasp", "Move", "Position", "Apply Pressure", "Move", "Release"]
    task, conf = model.predict(test_seq)
    print(f"\nPredicted task: {task} (Confidence: {conf:.4f})")

    # Filtered prediction with boosting
    boosted_task, boosted_conf = model.predict_with_filter_and_confidence_boost(
        test_seq,
        allowed_tasks=["Pick up and place", "Screw allen", "Screw hand 1"],
        min_confidence=0.1,
        boosts={"Pick up and place": 1.3}
    )
    print(f"\nFiltered/Boosted prediction: {boosted_task} (Confidence: {boosted_conf:.4f})")

    # Print all task confidences
    print("\nAll task confidence levels:")
    model.print_all_task_confidences(test_seq)




