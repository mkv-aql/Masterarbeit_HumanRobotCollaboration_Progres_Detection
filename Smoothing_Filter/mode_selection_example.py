import time
import random
from collections import Counter

# Simulated action classes
ACTIONS = ['Reach', 'Grasp', 'Move', 'Position', 'Release']

# Store final voted actions per second
voted_results = []

# Buffer to store incoming high-frequency actions
current_window = []

# Parameters
samples_per_second = 30  # e.g., 30 action predictions per second
duration_seconds = 2  # how many seconds to simulate

start_time = time.time()
last_vote_time = start_time

print("Starting data stream...")

while time.time() - start_time < duration_seconds:
    # Simulate receiving 1 action every ~1/30 second
    action = random.choice(ACTIONS)
    current_window.append(action)
    # print("Received Action:", action)
    print("Current Window:", current_window)

    time.sleep(1 / samples_per_second)

    # Check if 1 second has passed
    now = time.time()
    if now - last_vote_time >= 1.0:
        print("1 Second has passed. Voting...")
        if current_window:
            # Majority voting
            most_common = Counter(current_window).most_common(3)[0][0] # Get top 3, [0] for highest in the top 3, [0] of ('action', N count) = 'action'. [1][0] = second highest action
            voted_results.append(most_common)
            print(f"[{int(now - start_time)}s] Voted Action: {most_common}")
        else:
            voted_results.append(None)

        current_window = []  # reset for next second
        last_vote_time = now

print("\nFinal Voted Results:")
print(voted_results)


list = ["None","Reach","Grasp","None","Move","Position","None","Apply Pressure", "Reach"]
print(list)
most_common = Counter(list).most_common(2)[0][0]
print(f"Most common action: {most_common}")