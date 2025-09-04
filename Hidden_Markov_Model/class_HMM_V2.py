__author__ = 'mkv-aql'

import numpy as np
import json
from sklearn.preprocessing import LabelEncoder
from hmmlearn import hmm
import joblib
from collections import Counter


class TaskPredictor:
    # Mapping of model type IDs to human-readable names for reference
    MODEL_OPTIONS = {
        0: "Left-Right Multinomial HMM (Default)",
        1: "Left-Right Gaussian HMM (Continuous)",
        2: "Left-Right Multinomial HMM with Stronger Stay (Duration-constrained)",
        3: "Fully Connected Multinomial HMM (Free transitions)",
        4: "Customizable Transition Matrix HMM"
    }

    def __init__(self, task_list_path, model_type=0, encoder=None):
        # Initialize the TaskPredictor with task definitions and model configuration
        self.task_list_path = task_list_path
        self.model_type = model_type
        self.encoder = encoder if encoder else LabelEncoder()

        if self.model_type not in self.MODEL_OPTIONS:
            raise ValueError(
                f"Invalid model_type {self.model_type}. Available options: {list(self.MODEL_OPTIONS.keys())}")

        print(f"[INFO] Using model type {self.model_type}: {self.MODEL_OPTIONS[self.model_type]}")

        # Load task definitions from JSON
        self.task_to_action_sequences = self._load_task_sequences()
        self.task_names = list(self.task_to_action_sequences.keys())

        # Create and train the HMM model
        self.model = self._create_model()
        self._train_model()

    def _load_task_sequences(self):
        # Load the task-to-action mapping from a JSON file
        with open(self.task_list_path, 'r') as f:
            data = json.load(f)
        return data.get("Task list for the observer", {})

    def _create_model(self):
        # Create a Hidden Markov Model based on selected model_type
        n_states = len(self.task_to_action_sequences)

        if self.model_type == 0:
            # Left-Right HMM: favor staying in the current state or progressing to the next
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)
            transmat = np.zeros((n_states, n_states))
            for i in range(n_states):
                if i < n_states - 1:
                    transmat[i, i] = 0.95
                    transmat[i, i + 1] = 0.05
                else:
                    transmat[i, i] = 1.0
            model.startprob_ = np.array([1.0] + [0.0] * (n_states - 1))
            model.transmat_ = transmat

        elif self.model_type == 1:
            # Placeholder for Gaussian HMMs (not applicable unless using continuous values)
            model = hmm.GaussianHMM(n_components=n_states, n_iter=1000, random_state=42)

        elif self.model_type == 2:
            # Left-Right HMM with stronger bias to stay in the same state (e.g., for long tasks)
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)
            transmat = np.zeros((n_states, n_states))
            for i in range(n_states):
                if i < n_states - 1:
                    transmat[i, i] = 0.98
                    transmat[i, i + 1] = 0.02
                else:
                    transmat[i, i] = 1.0
            model.startprob_ = np.array([1.0] + [0.0] * (n_states - 1))
            model.transmat_ = transmat

        elif self.model_type == 3:
            # Fully connected HMM: equal chance to move to any state from any state
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)
            model.startprob_ = np.full(n_states, 1.0 / n_states)
            model.transmat_ = np.full((n_states, n_states), 1.0 / n_states)

        elif self.model_type == 4:
            # Custom HMM where transitions are defined by the user later
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)

        else:
            raise NotImplementedError(f"Model type {self.model_type} not implemented.")

        return model

    def _train_model(self):
        # Train the HMM using the provided task-to-action sequences

        # Collect all unique actions for label encoding
        all_actions = []
        for actions in self.task_to_action_sequences.values():
            all_actions.extend(actions)

        self.encoder.fit(all_actions)

        # Prepare sequences for training
        X_train = []
        lengths = []
        for task, actions in self.task_to_action_sequences.items():
            encoded_seq = self.encoder.transform(actions)
            X_train.extend(encoded_seq)
            lengths.append(len(encoded_seq))

        X_train = np.array(X_train).reshape(-1, 1)
        self.model.fit(X_train, lengths)

    def predict(self, batches, allowed_tasks=None):
        # Predict tasks from observed primitive action batches

        # Allow flat list input
        if all(isinstance(b, str) for b in batches):
            batches = [batches]

        # Flatten all batched actions
        flattened_observations = [action for batch in batches for action in batch]

        # Remove unknown/unseen actions
        valid_actions = set(self.encoder.classes_)
        filtered_observations = [a for a in flattened_observations if a in valid_actions]

        if len(filtered_observations) < len(flattened_observations):
            dropped = set(flattened_observations) - valid_actions
            print(f"[PREDICTOR] Warning: Dropped unknown actions: {dropped}")

        if not filtered_observations:
            print("[PREDICTOR] Warning: No valid actions left after filtering.")
            return []

        # Encode and run Viterbi decoding
        encoded_observations = self.encoder.transform(filtered_observations).reshape(-1, 1)
        logprob, hidden_states = self.model.decode(encoded_observations, algorithm="viterbi")

        # Map predicted states back to task names
        predicted_tasks = [self.task_names[state] for state in hidden_states]

        task_counts = Counter(predicted_tasks)

        if allowed_tasks:
            filtered_counts = {task: count for task, count in task_counts.items() if task in allowed_tasks}
            if not filtered_counts:
                print("[PREDICTOR] No allowed tasks were found in predictions. Returning closest match instead.")
                most_common_overall = max(task_counts, key=task_counts.get)
                return most_common_overall
            most_likely_task = max(filtered_counts, key=filtered_counts.get)
            return most_likely_task

        return predicted_tasks

    def save(self, path):
        # Save the trained model and encoder to a file
        joblib.dump({
            'model': self.model,
            'encoder': self.encoder,
            'task_names': self.task_names
        }, path)
        print(f"[INFO] Model saved to {path}")

    @classmethod
    def load(cls, path, task_list_path, model_type=0):
        # Load a previously saved model and reattach it to the class
        saved = joblib.load(path)
        instance = cls(task_list_path, model_type=model_type, encoder=saved['encoder'])
        instance.model = saved['model']
        instance.task_names = saved['task_names']
        print(f"[INFO] Model loaded from {path}")
        return instance

if __name__ == "__main__":
    # 1. Initialize the predictor with the JSON task file
    predictor = TaskPredictor(
        task_list_path='Task_list_1.json',
        model_type=0  # Left-Right Multinomial HMM (Default)
    )

    # 2. Define some observed primitive actions (in batches)
    batches = [
        ['Grasp', 'Release', 'Release', 'Grasp', 'Reach', 'Reach'],
        ['Position', 'Apply Pressure', 'Move', 'Position', 'Release'],
        ["Reach", "Grasp", "Move", "Position", "Release"]
    ]

    # 3. Predict task sequence (full path)
    all_predicted_tasks = predictor.predict(batches)
    print("Full predicted task sequence:")
    print(all_predicted_tasks)

    # 4. Predict only from a filtered subset of tasks
    filtered_prediction = predictor.predict(
        batches,
        allowed_tasks=["Pick up and place","Screw hand 1", "Screw allen"]
    )

    print("Most likely task (filtered):")
    print(filtered_prediction)