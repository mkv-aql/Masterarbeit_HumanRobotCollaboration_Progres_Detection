__author__ = 'mkv-aql'
import json
import os

from ProgressDetection.web_gui.modules.objectives_checklist.initialize_checklists import create_checklist
from ProgressDetection.web_gui.modules.settings import AVAILABLE_FILES_FULL_DIRECTORY as AFFD
from ProgressDetection.web_gui.modules.settings import CHOSEN_JSON_ID


class CreateChecklist:
    def __init__(self, args = False):
        self.initilize_objectives()

    def initilize_objectives(self):
        TASK_OBJECTIVES = []
        for i in range(len(AFFD)):
            print(AFFD[i])
            with open(f'{AFFD[i]}', 'r') as f:
                objective_list = json.load(f)
                TASK_OBJECTIVES.append(objective_list["Task List for the worker"])
        return TASK_OBJECTIVES

    def create_checklist(self, TASK_OBJECTIVES):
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

    def load_checklist(self, id=CHOSEN_JSON_ID):  # arbitrary default value
        TASK_OBJECTIVES = self.initilize_objectives()
        self.TASK_OBJECTIVES_CHECKLIST = self.create_checklist(self.TASK_OBJECTIVES)
        # Make sure 'index' is in range (0 <= index < len(TASK_OBJECTIVES_CHECKLIST))
        if id < 0 or id >= len(self.TASK_OBJECTIVES_CHECKLIST):
            id = 0  # fallback
        return self.TASK_OBJECTIVES_CHECKLIST[id]

    def mark_as_completed(self, task_id, objective_id):
        self.TASK_OBJECTIVES_CHECKLIST[task_id][objective_id]["completed"] = True


if __name__ == "__main__":
    instance = CreateChecklist()
    # instance.initilize_objectives()
    checklist = create_checklist(instance.initilize_objectives())
    print(checklist[0])