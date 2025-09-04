__author__ = 'mkv-aql'

from ProgressDetection.Task_List_Generator.class_Task_List_Generator_V3 import ObserverTaskManager

task_list_1_dir = "../task_lists/Task_list_1.json"
task_list_2_dir = "../task_lists/Task_list_2.json"
task_list_3_dir = "../task_lists/Task_list_3.json"
task_list_4_dir = "../task_lists/Task_list_4.json"
task_list_5_dir = "../task_lists/Task_list_5.json"

# Create an instance of the class with the path to your JSON file
manager = ObserverTaskManager(json_file_path=task_list_1_dir)

# Run the function
task_list = manager.generate_primitves()

