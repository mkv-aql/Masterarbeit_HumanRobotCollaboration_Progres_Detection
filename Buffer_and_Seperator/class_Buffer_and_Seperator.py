__author__ = 'mkv-aql'

class TriggeredWindowSplitterByNone:
    def __init__(self):
        # Holds the current segment of values
        self.current_window = []
        self.compiled_actions = []
        self.cleaned_compiled_actions = []

    def add_data(self, data_point):
        # Add each data point to the current window
        self.current_window.append(data_point)

        # If the point is a non-zero multiple of 3 or 7, it's a trigger
        if (data_point == "None"):
            reason = []
            # if data_point == "None":
            #     reason.append("None detected")
            # if data_point % 7 == 0:
            #     reason.append("multiple of 7")
            # print(f"Trigger at {data_point} ({' and '.join(reason)}): closing window → {self.current_window}") # Debug
            self.process_window() # Debug
            self.compiler()
            self.current_window = []

    def process_window(self):
        # This is your processing logic – replace with your own as needed
        # print(f"Processed window: {self.current_window}") # Debug
        pass

    def compiler(self):
        """
        Compiles the current window into a list of actions.
        Example:
            compiled actions: [['None'], ['Reach', 'Grasp', 'None'], ['Move', 'Position', 'None']]
        """
        # print(f"Compiled window: {self.current_window}") #debug
        self.compiled_actions.append(self.current_window)

    def cleaner(self):
        """
        Cleans the compiled actions list by removing None values and any empty lists.
        """

        self.cleaned_compiled_actions = [list(filter(lambda x: x != "None", sublist)) for sublist in self.compiled_actions]
        # Remove empty lists
        self.cleaned_compiled_actions = [sublist for sublist in self.cleaned_compiled_actions if sublist]
        # print(f"Cleaned compiled actions: {self.cleaned_compiled_actions}") # Debug

    def separate(self, data_stream):
        """
        Takes in static data and runs a loop to check if the data point is a None.
        """

        for idx, data in enumerate(data_stream):

            # Add each data point to the current window
            self.current_window.append(data)
            # print("data:", data) # Debug
            # print("self.current_window:", self.current_window) # Debug

            # If the point is a none or end of data stream, it's a trigger
            if (data == "None") or (idx == len(data_stream) - 1):
                # reason = []
                # if data == "None":
                #     reason.append("None detected")
                # if data_point % 7 == 0:
                #     reason.append("multiple of 7")
                # print(f"Trigger at {data_point} ({' and '.join(reason)}): closing window → {self.current_window}") # Debug
                self.process_window()
                self.compiler()
                self.current_window = []

            else:
                continue

            self.cleaner() # Run the cleaner after each data point for updated cleaned actions

    def get(self):
        return self.compiled_actions, self.cleaned_compiled_actions

    def flush(self):
        """
        Flush the compiled actions and cleaned compiled actions.
        """
        self.compiled_actions = []
        self.cleaned_compiled_actions = []
        self.current_window = []


class TriggeredWindowSplitterByTime:
    def __init__(self, fps=30, duration_seconds=3):
        # Calculate the number of frames per time window
        self.frames_per_window = fps * duration_seconds
        self.current_window = []
        self.compiled_actions = []
        self.cleaned_compiled_actions = []
        self.latest_actions = []

    def add_data(self, data_point):
        self.current_window.append(data_point)

        # When the window reaches the specified time size, compile and reset
        if len(self.current_window) >= self.frames_per_window:
            self.process_window()
            self.compiler()
            self.latest_actions = self.current_window
            self.current_window = []
            self.cleaner()

    def process_window(self):
        # Placeholder for any processing needed per window
        pass

    def compiler(self):
        """
        Appends the current window to compiled actions.
        """
        self.compiled_actions.append(self.current_window)

    def cleaner(self):
        """
        Cleans the compiled actions list by removing 'None' values and empty lists.
        """
        self.cleaned_compiled_actions = [
            list(filter(lambda x: x != "None", sublist)) for sublist in self.compiled_actions
        ]
        self.cleaned_compiled_actions = [sublist for sublist in self.cleaned_compiled_actions if sublist]

    def separate(self, data_stream):
        """
        Splits a fixed dataset into windows based on time (frames).
        """
        for data_point in data_stream:
            self.add_data(data_point)

        # Handle any leftover data at the end
        if self.current_window:
            self.process_window()
            self.compiler()
            self.cleaner()
            self.current_window = []

    def get(self):
        return self.latest_actions, self.compiled_actions, self.cleaned_compiled_actions

    def flush(self):
        """
        Clears all stored data.
        """
        self.compiled_actions = []
        self.cleaned_compiled_actions = []
        self.current_window = []
        self.latest_actions = []




if __name__ == "__main__":
    # Example usage
    splitter = TriggeredWindowSplitterByNone()
    data_stream = ["None","Reach","Grasp","None","Move","Position","None","Apply Pressure", "Reach",
			"Grasp", "None","Move","Position","Apply Pressure","Move", "None","Release"]

    # for data in data_stream:
    #     splitter.add_data(data)


    splitter.separate(data_stream)


    print(f"Final window: {splitter.current_window}")
    print(f'Final compiled actions: {splitter.compiled_actions}')
    splitter.cleaner()
    print(f'Final cleaned compiled actions: {splitter.cleaned_compiled_actions}')

    compiled_actions, cleaned_compiled_actions = splitter.get()
    print(f"Compiled actions: {compiled_actions}")
    print(f"Cleaned compiled actions: {cleaned_compiled_actions}")


    # Example usage of the TriggeredWindowSplitterByTime
    splitter_2 = TriggeredWindowSplitterByTime(duration_seconds=3)

    # Simulate a data stream
    # for i in range(270):  # Simulates 9 seconds of data
    #     action = "Action" if i % 45 != 0 else "None"
    #     splitter_2.add_data(action)

    data = ["Action" if i % 50 != 0 else "None" for i in range(300)]

    splitter_2.separate(data)
    compiled, cleaned = splitter_2.get()
    print("Compiled:", compiled)
    print("Cleaned:", cleaned)
    print("len of comipiled:", len(compiled))
    print("len of cleaned:", len(cleaned))
    print("len of each element in compiled:", [len(i) for i in compiled])
    print("len of each element in cleaned:", [len(i) for i in cleaned])

"""
IGNORE

"Screw hand 1":[
			"Reach",
			"Grasp",
			"Move",
			"Position",
			"Apply Pressure"
			]
"""