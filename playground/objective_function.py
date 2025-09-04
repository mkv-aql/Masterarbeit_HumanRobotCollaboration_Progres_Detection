__author__ = 'mkv-aql'

import numpy as np


def calculate_task_probabilities(votes, total_voters):
    """
    Calculate the probability for each task based on votes.
    """
    return votes / total_voters


def calculate_objective(y_true, p_pred):
    """
    Calculate the log-likelihood (similar to cross-entropy loss).
    """
    epsilon = 1e-10  # to avoid log(0)
    p_pred = np.clip(p_pred, epsilon, 1 - epsilon)

    log_likelihood = y_true * np.log(p_pred) + (1 - y_true) * np.log(1 - p_pred)
    return np.sum(log_likelihood)


def main():
    # Example setup
    total_voters = 5

    # votes for each task (out of 5 voters)
    votes = np.array([5, 3, 1, 4, 0])  # e.g., votes for 5 different tasks

    # Ground truth: was the task actually happening?
    y_true = np.array([1, 1, 0, 1, 0])

    # Step 1: Calculate task detection probabilities
    p_pred = calculate_task_probabilities(votes, total_voters)

    print("Predicted probabilities:", p_pred)

    # Step 2: Calculate the objective function value
    objective_value = calculate_objective(y_true, p_pred)

    print("Objective function value:", objective_value)


if __name__ == "__main__":
    main()
