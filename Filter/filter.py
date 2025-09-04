__author__ = 'mkv-aql'

class FilterData:
    """
    A class to filter data based on a given condition.
    """

    def __init__(self):
        """
        Initialize the FilterData class with a condition.

        :param condition: A function that takes a data point and returns True if it should be included, False otherwise.
        """
        self.condition = None
        self.rank_1 = []
        self.rank_2 = []
        self.rank_3 = []

        # Action change filter
        self.previous_action = None
        self.filtered_actions = []

    def filter(self, data):
        """
        Filter the data based on the condition.

        :param data: An iterable of data points to be filtered.
        :return: A list of data points that meet the condition.
        """
        if data[0][0] == 'None' or self.condition == None:
            return None

        return [point for point in data if self.condition(point)]

    def rank_sort(self, data):
        """
        Will receive data stream
        Each data is like so: [['Position', 0.1], ['Release', 0.26], ['Reach', 0.15], ['Apply Pressure', 0.19], ['Move', 0.04], ['Grasp', 0.26], ['None', 0.0]]

        will sort the list and return the rank 1 and rank 2.
        """
        # check if data is empty, if so, return None
        if not data:
            return 'None', 'None', 'None'

        # create copy of data to avoid modifying the original data
        data_copy = data.copy()

        # check if data is None, if so, all ranks will be appended with 'None'
        if data_copy[0][0] == 'None':
            self.rank_1.append('None')
            self.rank_2.append('None')
            self.rank_3.append('None')
            return self.rank_1, self.rank_2, self.rank_3

        # get the highest confident level and the action and input into rank_1, only take the action_primitive
        self.rank_1.append(max(data_copy, key=lambda x: x[1])[0]) # Append only the action_primitive without confidence level
        # self.rank_1.append(max(data, key=lambda x: x[1]))
        data_copy.remove(max(data_copy, key=lambda x: x[1])) # Removed the highest to get the second highest
        # get the second highest confident level and the action and input into rank_2
        self.rank_2.append(max(data_copy, key=lambda x: x[1])[0]) # Append only the action_primitive without confidence level
        # self.rank_2.append(max(data, key=lambda x: x[1]))
        data_copy.remove(max(data_copy, key=lambda x: x[1]))
        # get the third highest confident level and the action and input into rank_3
        self.rank_3.append(max(data_copy, key=lambda x: x[1])[0])
        # self.rank_3.append(max(data, key=lambda x: x[1]))



    def flush(self):
        """
        Flush the ranks.
        """
        self.rank_1 = []
        self.rank_2 = []
        self.rank_3 = []

        # Action change filter
        self.previous_action = None
        self.filtered_actions = []

    def get(self):

        return self.rank_1, self.rank_2, self.rank_3

    def rank_sort_big_list(self, data):
        """
        Will receive data stream like so:
        [[['Grasp', 0.11], ['Position', 0.14], ['Reach', 0.14], ['Apply Pressure', 0.06], ['Move', 0.17], ['None', 0.16], ['Release', 0.28]],
        [['Grasp', 0.11], ['Position', 0.14], ['Reach', 0.14], ['Apply Pressure', 0.06], ['Move', 0.17], ['None', 0.16], ['Release', 0.28]], and so on]

        Then loops through the data and calls rank_sort on each data point.
        """

        for i in data:
            self.rank_sort(i)

    def action_change_filter(self, data):
        filtered_batches = []
        for batch in data:
            if not batch:
                filtered_batches.append([])
                continue
            filtered = [batch[0]]
            for action in batch[1:]:
                if action != filtered[-1]:
                    filtered.append(action)
            filtered_batches.append(filtered)
        return filtered_batches

    def action_change_filter_flat(self, data):
        filtered_batches_flat = []
        local_previous_action = None
        for batch in data:
            for action in batch:
                if action != local_previous_action:
                    filtered_batches_flat.append(action)
                    local_previous_action = action
        return filtered_batches_flat

    def single_action_change_filter(self, action):
        """
        Appends the action only if it differs from the last one.
        """
        if action != self.previous_action:
            self.filtered_actions.append(action)
            self.previous_action = action

    def get_filtered_actions(self):
        return self.filtered_actions

    # def flush(self):
    #     """
    #     Flush the filtered actions.
    #     """
    #     self.filtered_actions = []
    #     self.previous_action = None




if __name__ == "__main__":
    # Example usage
    data_stream = [['Position', 0.1], ['Release', 0.26], ['Reach', 0.15], ['Apply Pressure', 0.19], ['Move', 0.04], ['Grasp', 0.26], ['None', 0.0]]
    # Example of a None detection
    data_stream_2 = [['None', 0.99]]
    # Example 3, data stream with None detection bigger than other actions
    data_stream_3 = [['Position', 0.1], ['Release', 0.26], ['Reach', 0.15], ['Apply Pressure', 0.19], ['Move', 0.04], ['Grasp', 0.26], ['None', 0.5]]

    # Define a condition function
    # def condition(data_point):
    #     return data_point[1] > 0.2


    # Create an instance of FilterData
    filter_data = FilterData()

    # Filter the data
    filtered_data = filter_data.filter(data_stream)

    print("Filtered Data:", filtered_data)

    # Rank the data
    filter_data.rank_sort(data_stream)
    rank_1, rank_2, rank_3 = filter_data.get()

    print("Rank 1:", rank_1)
    print("Rank 2:", rank_2)
    print("Rank 3:", rank_3)

    # Rank the data
    filter_data.rank_sort(data_stream_2)
    rank_1, rank_2, rank_3 = filter_data.get()
    print()
    print("Rank 1:", rank_1)
    print("Rank 2:", rank_2)
    print("Rank 3:", rank_3)

    # Rank the data
    filter_data.rank_sort(data_stream_3)
    rank_1, rank_2, rank_3 = filter_data.get()
    print()
    print("Rank 1:", rank_1)
    print("Rank 2:", rank_2)
    print("Rank 3:", rank_3)

    # Flush the ranks
    filter_data.flush()
    rank_1, rank_2, rank_3 = filter_data.get()
    print()
    print("Flushed Ranks:")
    print("Rank 1:", rank_1)
    print("Rank 2:", rank_2)
    print("Rank 3:", rank_3)




