__author__ = 'mkv-aql'
import json
import os
from ProgressDetection.web_gui.modules import settings
from ProgressDetection.web_gui.modules.settings import CHOSEN_JSON_ID

DATA_FOLDER = "../../data"
DATA_FOLDER = "D:\\Users\\AGAM MUHAJIR\\Documents\\Projects\\assemblystepestimation\\ProgressDetection\\web_gui\\data"
# Check if the folder exists
if not os.path.exists(DATA_FOLDER):
    # If not, create it
    DATA_FOLDER = "data"

AVAILABLE_FILES = ["Task_list_1.json",
                    "Task_list_2.json",
                    "Task_list_3.json",
                    "Task_list_4.json",
                    "Task_list_5.json"
                   ]

def initilize_objectives():
    TASK_OBJECTIVES = []
    for i in range(len(AVAILABLE_FILES)):
        # print(AVAILABLE_FILES[i])
        with open(f'{DATA_FOLDER}/{AVAILABLE_FILES[i]}', 'r') as f:
            objective_list = json.load(f)
            TASK_OBJECTIVES.append(objective_list["Task List for the worker"])
    return TASK_OBJECTIVES

# TASK_OBJECTIVES = []
#
# for i in range(len(AVAILABLE_FILES)):
#     with open(f'{DATA_FOLDER}/{AVAILABLE_FILES[i]}', 'r') as f:
#         objective_list = json.load(f)
#         TASK_OBJECTIVES.append(objective_list["Task List for the worker"])



def create_checklist(TASK_OBJECTIVES):
    TASK_OBJECTIVES_CHECKLIST = []
    for task_objectives in TASK_OBJECTIVES:
        single_file_checklist = []
        for j, objective_name in enumerate(task_objectives):
            single_file_checklist.append({
                "id": j,
                "task": objective_name,
                "done": False
            })
        TASK_OBJECTIVES_CHECKLIST.append(single_file_checklist)
    return TASK_OBJECTIVES_CHECKLIST

# TASK_OBJECTIVES_CHECKLIST = []
#
# for i in range(len(TASK_OBJECTIVES)):
#     task_objectives = TASK_OBJECTIVES[i]
#     task_objectives_checklist = []
#     for j in range(len(task_objectives)):
#         task_objectives_checklist.append({
#             "objective": task_objectives[j],
#             "completed": False
#         })
#     TASK_OBJECTIVES_CHECKLIST.append(task_objectives_checklist)



# Load checklist from file or use defaults
def load_checklist(id = settings.CHOSEN_JSON_ID): # arbitrary default value
    TASK_OBJECTIVES = initilize_objectives()
    TASK_OBJECTIVES_CHECKLIST = create_checklist(TASK_OBJECTIVES)
    # Make sure 'index' is in range (0 <= index < len(TASK_OBJECTIVES_CHECKLIST))
    if id < 0 or id >= len(TASK_OBJECTIVES_CHECKLIST):
        id = 0  # fallback
    return TASK_OBJECTIVES_CHECKLIST[id]

# Save checklist to file
def save_checklist(checklist):
    pass
    # with open(CHECKLIST_FILE, "w") as f:
    #     json.dump(checklist, f, indent=4)

def mark_as_completed(task_id, objective_id):
    TASK_OBJECTIVES_CHECKLIST[task_id][objective_id]["done"] = True

if __name__ == "__main__":
    TASK_OBJECTIVES = initilize_objectives()
    print(TASK_OBJECTIVES[0])
    TASK_OBJECTIVES_CHECKLIST = create_checklist(TASK_OBJECTIVES)
    print(TASK_OBJECTIVES_CHECKLIST[0])
    print(TASK_OBJECTIVES_CHECKLIST[0][0])
    print(TASK_OBJECTIVES_CHECKLIST[0][0]["task"])
    print(TASK_OBJECTIVES_CHECKLIST[0][0]["done"])
    TASK_OBJECTIVES_CHECKLIST[0][0]["done"] = True
    print(TASK_OBJECTIVES_CHECKLIST[0][0])
