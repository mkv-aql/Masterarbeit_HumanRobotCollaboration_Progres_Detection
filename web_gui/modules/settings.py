__author__ = 'mkv-aql'

"""
Task_list_1.json
Task_list_2.json
Task_list_3.json
Task_list_4.json
Task_list_5.json
"""

# TASK LIST SETTTINGS
# -------------------
TASK_LIST_DIR = "../task_lists"
task_list_number = {
    1: "Task_list_1.json",
    2: "Task_list_2.json",
    3: "Task_list_3.json",
    4: "Task_list_4.json",
    5: "Task_list_5.json"
}
CHOSEN_JSON_NAME = task_list_number[1] # Select task number from 1 to 5
CHOSEN_JSON_ID = 1  # Select task ID from 0 to 4

"""
Applying noise to the distribution probability list, default settings:
High probability (True) actions: from 60 to 100
Low probability (False) actions: from 0 + noise_probability to 60 + overlap + noise_probability
"""
# DATA STREAM SETTINGS
# --------------------
NO_OF_FALSE_ACTIONS = 4  # Number of false actions to insert into distribution probability list
NOISE_PROBABILITY = 10  # 0 to 100, 0 lowest possibility of false actions. Default is 10. Higher noise probability means higher chance of false actions being higher than true actions
OVERLAP = 10  # 0 to 40, 0 is no overlap. Default is 10. Higher overlap means higher chance of false actions being higher than true actions
SIMULATED_DELAY_MIN = 0  # Minimum delay to simulate data stream. 0 is default. can be overridden by the run_threaded_function function
SIMULATED_DELAY_MAX = 0  # Maximum delay to simulate data stream. 0 is default. can be overridden by the run_threaded_function function
RUN_TIME = 0  # 0 is infinite loop, else run for the specified time
PRINT_STEPS = False  # True to print each step of the process
PRINT_STEPS_DELAY = 0.5  # Delay between each step print

# INITIALIZE TASK CHECKLIST
# ---------------------
DATA_FOLDER = "D:\\Users\\AGAM MUHAJIR\\Documents\\Projects\\assemblystepestimation\\ProgressDetection\\web_gui\\data"
AVAILABLE_FILES = ["Task_list_1.json",
                    "Task_list_2.json",
                    "Task_list_3.json",
                    "Task_list_4.json",
                    "Task_list_5.json"
                   ]
AVAILABLE_FILES_FULL_DIRECTORY = [str(f'{DATA_FOLDER}/{i}') for i in AVAILABLE_FILES] # WIll put within another list
# print(AVAILABLE_FILES_FULL_DIRECTORY)

# Remove 1 layer of list
# [AVAILABLE_FILES_FULL_DIRECTORY] = AVAILABLE_FILES_FULL_DIRECTORY


