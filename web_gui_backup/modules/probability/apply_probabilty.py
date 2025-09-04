__author__ = 'mkv-aql'
import random

def apply_prob(priority, overlap = 0):
    """
            overlap is the amount of overlap between the two lists.
            higher overlap means the 'false' actions will have a likely higher probability of being chosen.
            simply, higher overlap means higher noise.
    """

    if priority == 'high':
        probability = random.randint(60, 100)
    if priority == 'low':
        probability = random.randint(10, 60 + overlap)
    return probability

