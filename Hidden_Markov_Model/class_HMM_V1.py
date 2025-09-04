__author__ = 'mkv-aql'

import numpy as np
import json
from sklearn.preprocessing import LabelEncoder
from hmmlearn import hmm
import joblib


class TaskPredictor:
    # This class implements a Hidden Markov Model (HMM) for task prediction based on observed actions.

    # Private variables:
    MODEL_OPTIONS = {
        0: "Left-Right Multinomial HMM (Default)",
        1: "Left-Right Gaussian HMM (Continuous)",
        2: "Left-Right Multinomial HMM with Stronger Stay (Duration-constrained)",
        3: "Fully Connected Multinomial HMM (Free transitions)",
        4: "Customizable Transition Matrix HMM"
    }

    def __init__(self, task_list_path, model_type=0, encoder=None):

        self.task_list_path = task_list_path
        self.model_type = model_type
        self.encoder = encoder if encoder else LabelEncoder()

        if self.model_type not in self.MODEL_OPTIONS:
            raise ValueError(
                f"Invalid model_type {self.model_type}. Available options: {list(self.MODEL_OPTIONS.keys())}")

        print(f"[INFO] Using model type {self.model_type}: {self.MODEL_OPTIONS[self.model_type]}")

        self.task_to_action_sequences = self._load_task_sequences()
        self.task_names = list(self.task_to_action_sequences.keys())

        self.model = self._create_model()
        self._train_model()

    def _load_task_sequences(self):
        with open(self.task_list_path, 'r') as f:
            data = json.load(f)
        return data.get("Task list for the observer", {})

    def _create_model(self):
        n_states = len(self.task_to_action_sequences)

        if self.model_type == 0:
            # Default Left-Right Multinomial HMM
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
            # Left-Right Gaussian HMM (for continuous values, placeholder)
            model = hmm.GaussianHMM(n_components=n_states, n_iter=1000, random_state=42)

        elif self.model_type == 2:
            # Left-Right Multinomial with Stronger Stay (0.98 stay probability)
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
            # Fully Connected Multinomial HMM (no transition constraints)
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)
            model.startprob_ = np.full(n_states, 1.0 / n_states)
            model.transmat_ = np.full((n_states, n_states), 1.0 / n_states)

        elif self.model_type == 4:
            # Customizable Transition Matrix (User-defined later)
            model = hmm.MultinomialHMM(n_components=n_states, n_iter=1000, random_state=42)
            # No transmat set yet — assume user will set later externally

        else:
            raise NotImplementedError(f"Model type {self.model_type} not implemented.")

        return model

    def _train_model(self):
        # Gather all actions for fitting the encoder
        all_actions = []
        for actions in self.task_to_action_sequences.values():
            all_actions.extend(actions)

        # Fit the encoder
        self.encoder.fit(all_actions)

        # Prepare training data
        X_train = []
        lengths = []
        for task, actions in self.task_to_action_sequences.items():
            encoded_seq = self.encoder.transform(actions)
            X_train.extend(encoded_seq)
            lengths.append(len(encoded_seq))

        X_train = np.array(X_train).reshape(-1, 1)

        # Train the model
        self.model.fit(X_train, lengths)

    # def predict(self, batches):
    #     """
    #     Predicts the task sequence based on batches of detected actions.
    #
    #     Args:
    #         batches (list of lists): Each sublist is a batch of actions detected.
    #
    #     Returns:
    #         list: Predicted task names.
    #     """
    #     # Flatten the batches
    #     flattened_observations = [action for batch in batches for action in batch]
    #
    #     # Encode observations
    #     encoded_observations = self.encoder.transform(flattened_observations).reshape(-1, 1)
    #
    #     # Decode using the HMM
    #     logprob, hidden_states = self.model.decode(encoded_observations, algorithm="viterbi")
    #
    #     # Map hidden states to task names
    #     predicted_tasks = [self.task_names[state] for state in hidden_states]
    #
    #     return predicted_tasks

    def predict(self, batches):
        """
        Predicts the task sequence based on batches of detected actions.
        Automatically filters out unseen labels.

        Args:
            batches (list of lists): Each sublist is a batch of actions detected.

        Returns:
            list: Predicted task names.
        """
        # Normalize input: if a flat list of strings is passed instead of list of lists
        if all(isinstance(b, str) for b in batches):
            batches = [batches]

        # Flatten the batches
        flattened_observations = [action for batch in batches for action in batch]

        # Filter out unknown actions
        valid_actions = set(self.encoder.classes_)
        filtered_observations = [a for a in flattened_observations if a in valid_actions]

        # Warn if any were dropped
        if len(filtered_observations) < len(flattened_observations):
            dropped = set(flattened_observations) - valid_actions
            print(f"[PREDICTOR] Warning: Dropped unknown actions: {dropped}")

        # Handle empty after filtering
        if not filtered_observations:
            print("[PREDICTOR] Warning: No valid actions left after filtering.")
            return []

        # Encode observations
        encoded_observations = self.encoder.transform(filtered_observations).reshape(-1, 1)

        # Decode using the HMM
        logprob, hidden_states = self.model.decode(encoded_observations, algorithm="viterbi")

        # Map hidden states to task names
        predicted_tasks = [self.task_names[state] for state in hidden_states]

        return predicted_tasks

    def save(self, path):
        """
        Save the trained HMM model and label encoder to a file.
        """
        joblib.dump({
            'model': self.model,
            'encoder': self.encoder,
            'task_names': self.task_names
        }, path)
        print(f"[INFO] Model saved to {path}")

    @classmethod
    def load(cls, path, task_list_path, model_type=0):
        """
        Load a previously saved HMM model and encoder.

        Args:
            path (str): Path to the saved model file.
            task_list_path (str): Path to the task list (used only to align class instantiation).
            model_type (int): Must match the model type used when saved.

        Returns:
            TaskPredictor: Instance with the loaded model and encoder.
        """
        saved = joblib.load(path)
        instance = cls(task_list_path, model_type=model_type, encoder=saved['encoder'])
        instance.model = saved['model']
        instance.task_names = saved['task_names']
        print(f"[INFO] Model loaded from {path}")
        return instance


if __name__ == "__main__":
    # Create the predictor
    predictor = TaskPredictor(
        task_list_path='Task_list_1.json',
        model_type=0  # 0 = Default Left-Right HMM
    )

    # Example batches of observations
    # batches = [
    #     ['Position'],
    #     ['Position', 'Position', 'Position', 'Grasp'],
    #     ['Move', 'Grasp', 'Position'],
    #     ['Position'],
    #     ['Position', 'Reach', 'Grasp', 'Move', 'Move', 'Move', 'Position', 'Move', 'Grasp']
    # ]

    batches = [['Grasp', 'Release', 'Release', 'Grasp', 'Reach', 'Reach', 'Reach', 'Reach', 'Position', 'Position',
                'Position', 'Reach'], ['Grasp', 'Grasp', 'Grasp', 'Grasp', 'Apply Pressure', 'Apply Pressure',
                                       'Apply Pressure', 'Apply Pressure', 'Move', 'Move', 'Move', 'Move', 'Position',
                                       'Position', 'Position', 'Position', 'Release', 'Release', 'Release', 'Release']]

    # Predict tasks
    predicted_tasks = predictor.predict(batches)

    print(predicted_tasks)




