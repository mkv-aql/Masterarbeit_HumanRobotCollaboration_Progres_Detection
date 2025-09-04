__author__ = 'mkv-aql'
import json


class TaskList:
    """
    Class to track what tasks has been done in the task list.
    """

    def __init__(self, task_list=None, task_lists_dir='Task_list_1.json'):
        self.task_list = task_list

        # self.task_lists_dir = 'ProgressDetection\\task_lists'
        self.task_lists_dir = task_lists_dir

    def load_task_list(self, task_list_number=1):
        """
        Load the task list from the file.
        :param task_list_number: The number of the task list to load.
        :return: None
        """

        # with open(f'{self.task_lists_dir}\\Task_list_{task_list_number}.json', 'r') as f:
        #     self.task_list = json.load(f)


        with open(f'{self.task_lists_dir}', 'r') as f:
            self.task_list = json.load(f)

    def map_task_list(self):
        """
        Map the task list of the worker to the task list of the observer.
        Example:
        Task list for the worker: ['Hammering punch': "Take the hammer and the punch and mark the center point of the holes"]
        """
        self.mapped_task_list = {key: value for key, value in zip(self.task_list['Task list for the observer'].keys(), self.task_list['Task List for the worker'])}



    def create_check_list(self):
        """
        Create a check list from the task list.
        :return: None
        """
        # Clean out the task list just in case
        self.task_list_done = {}
        self.task_list_not_done = self.mapped_task_list


    def check_off_task_list(self, task_key, delete_key=False):
        """
        Check or cross out the task list for the given task name.
        :param task_name: The name of the task to check.
        :return: None
        """

        # Check if the task is in the task list
        if task_key in self.task_list_not_done:
            # Add the task to the done list
            self.task_list_done[task_key] = self.task_list_not_done[task_key]

            if delete_key:
                # Remove the task from the done list
                del self.task_list_not_done[task_key]
        else:
            print(f'Task {task_key} not found in task list.')

    def check_off_task_list_by_index(self, index):
        """
        Check or cross out the task list for the given task name.
        :param index: The index of the task to check.
        :return: None
        """
        if index < len(self.task_list_not_done):
            task_key = list(self.task_list_not_done.keys())[index]
            self.check_off_task_list(task_key)
        else:
            print(f'Index {index} out of range.')

    def uncheck_task_list(self, task_key):
        self.task_list_done = {key: value for key, value in self.task_list_done.items() if key != task_key}

    def reset(self):
        """
        Reset the task list.
        :return: None
        """
        self.task_list_done = {}
        self.task_list_not_done = self.mapped_task_list
        self.remaining_task_list = {}

    def show_current_task_list(self):
        """
        Show the current task list.
        :return: None
        """
        print(f'Task list done: {self.task_list_done}')
        print(f'Task list not done: {self.task_list_not_done}')

    def show_size_of_task_list(self):
        """
        Show the size of the task list.
        :return: None
        """
        print(f'Size of task list done: {len(self.task_list_done)}')
        print(f'Size of task list not done: {len(self.task_list_not_done)}')

    def get_remaining_task_list(self):
        """
        Updates the remaining task list.
        Get the remaining task list by removing keys from task list not done using keys from task list done.
        Create a new dict with the remaining task list.
        :return: return the remaining task list dict
        """

        self.remaining_task_list = {key: value for key, value in self.task_list_not_done.items() if key not in self.task_list_done}
        return self.remaining_task_list

    def get_current_task(self):
        """
        Get the current task list.
        :return: return the current task list dict with its value or guide
        Example:
        'Hammering punch': "Take the hammer and the punch and mark the center point of the holes"
        """
        return list(self.remaining_task_list.keys())[0], list(self.remaining_task_list.values())[0]  if self.remaining_task_list else None

    def get_current_action_list(self):
        """
        Get the current action list.
        :return: return the current action list dict with its value or guide
        Example:
        'Hammering punch': "Take the hammer and the punch and mark the center point of the holes"
        """
        # Get the current task list
        # current_task = list(self.remaining_task_list.keys())[0]
        # self.current_action_list = self.remaining_task_list[current_task]
        #
        #
        # return self.current_action_list if self.remaining_task_list else None

        if not self.remaining_task_list:
            print("No remaining tasks.")
            return None

        current_task_name = list(self.remaining_task_list.keys())[0]

        if 'Task list for the observer' not in self.task_list:
            print("Observer task list not found in loaded data.")
            return None

        observer_task_list = self.task_list['Task list for the observer']

        if current_task_name in observer_task_list:
            return observer_task_list[current_task_name]
        else:
            print(f'Task \"{current_task_name}\" not found in the observer task list.')
            return None

    def create(self):
        """
        Create the task list.
        :return: None
        """
        self.load_task_list()
        self.map_task_list()
        self.create_check_list()
        self.get_remaining_task_list()



if __name__ == "__main__":
    task_list = TaskList()
    task_list.create() # Generate the task list
    task_list.show_current_task_list() # Show the current task list
    task_list.show_size_of_task_list() # Show the size of the task list

    current_task = task_list.get_current_task() # Get the current task
    print(f'Current Task: {current_task}')

    print(f'\n \tChecking off Pick up and place \n')
    task_list.check_off_task_list('Pick up and place', delete_key=False) # Example task name done, delete_key=True will remove the task from the not done list
    task_list.show_current_task_list() # Show the current task list
    task_list.show_size_of_task_list() # Show the size of the task list
    task_list.get_remaining_task_list() # UPDATE all changes, can also get the remaining task list
    current_task, current_instruction = task_list.get_current_task()
    print(f'Current task: {current_task}')  # Get the current task
    print(f'Current instruction: {current_instruction}')  # Get the current task

    remaining = task_list.get_remaining_task_list() # Get the remaining task list
    print(f'Remaining task list size: {len(remaining)}')

    print(f'\n Checking off with index \n')
    task_list.check_off_task_list_by_index(0) # Example task name done
    task_list.check_off_task_list_by_index(1)
    task_list.check_off_task_list_by_index(2)
    task_list.check_off_task_list_by_index(3)
    task_list.check_off_task_list_by_index(0) # Example of checking off the same task again
    task_list.show_current_task_list() # Show the current task list
    task_list.show_size_of_task_list() # Show the size of the task list

    remaining = task_list.get_remaining_task_list()  # Get the remaining task list
    print(f'Remaining task list size: {len(remaining)}')

    print(f'\n Input back \'Pick up and place\' \n')
    task_list.uncheck_task_list('Pick up and place')  # Example of unchecking a task
    task_list.show_current_task_list() # Show the current task list
    task_list.show_size_of_task_list() # Show the size of the task list

    remaining = task_list.get_remaining_task_list()  # Get the remaining task list
    print(f'Remaining task list size: {len(remaining)}')
    # print(f'Remaining task list: {remaining}')

    print(f'\n Removing again \'pick up and place\' and get the latest task \n')
    task_list.check_off_task_list('Pick up and place')  # Example task name done
    remaining = task_list.get_remaining_task_list()  # Get the remaining task list
    print(f'Remaining task list size: {len(remaining)}')

    current_task, current_instruction = task_list.get_current_task()
    print(f'Current task: {current_task}')  # Get the current task
    print(f'Current instruction: {current_instruction}')  # Get the current task
    current_action_list = task_list.get_current_action_list()
    print(f'Current action list: {current_action_list}')  # Get the current task