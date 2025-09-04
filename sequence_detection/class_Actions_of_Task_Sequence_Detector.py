from ProgressDetection.task_lists import class_Task_List_Tracker as tracker
from collections import Counter


class ActionSequenceDetector:
    def __init__(self):
        """
        Initialize the ActionSequenceDetector class.
        """
        self.window_size_3 = []
        self.window_size_2 = []
        self.recent_actions = []
        self.max_sequence_length = 0  # Maximum length of the sequence to check for matches
        self.global_index = -1  # Tracks position in the stream
        self.matched_sequences = []  # Store match info here
        self.matched_sequences_unique = []  # Store match info here

        # Dual ranking sequence detector
        self.matched_patterns_set = set()
        self.action_sequence_detector = None # Tobe turned to object later

    def get_sequence(self, sequence, window_size=None):
        """
        Get compiled action sub-sequences of window sizes 2 and 3.
        :param sequence: List of actions.
        :param window_size: Optional specific window size.
        :return: Tuple (window_size_2, window_size_3) if window_size is None, else list of sub-sequences.
        """

        def sliding_window(seq, size):
            return [seq[i:i + size] for i in range(len(seq) - size + 1)]

        if not isinstance(sequence, list):
            print("Input sequence must be a list.")
            return []

        if window_size:
            return sliding_window(sequence, window_size)

        self.window_size_2 = sliding_window(sequence, 2)
        self.window_size_3 = sliding_window(sequence, 3)
        self.max_sequence_length = max(len(seq) for seq in self.window_size_2 + self.window_size_3) # => 3 because window size 3 is the largest
        return self.window_size_2, self.window_size_3, self.window_size_2+self.window_size_3

    def process_action_stream(self, action, reference_lists):
        """
        Process incoming action, update the recent actions window, and check for matches.
        """
        self.global_index += 1 # Increment the global index for each action
        self.recent_actions.append(action)

        # Keep only up to max length
        if len(self.recent_actions) > self.max_sequence_length:
            self.recent_actions.pop(0)

        self.check_for_match(reference_lists) # Check for matches
        self.check_for_unique_match(reference_lists) # Check for unique matches

    def process_action_stream_dual(self, rank_1, rank_2, reference_lists):
        """
        Process incoming dual action, rank 1 and 2 simultaniously.
        """
        self.global_index += 1
        self.recent_actions.append(rank_1)
        if len(self.recent_actions) > self.max_sequence_length:
            self.recent_actions.pop(0)

        for ref in reference_lists:
            ref_len = len(ref)
            if len(self.recent_actions) >= ref_len:
                window = self.recent_actions[-ref_len:]
                if window == ref:
                    self._store_match(ref, self.global_index - ref_len + 1, self.global_index)
                    break
                if window[:-1] == ref[:-1] and rank_2 == ref[-1]:
                    self._store_match(ref, self.global_index - ref_len + 1, self.global_index)
                    break

    def _store_match(self, ref, start_idx, end_idx):
        match_info = {
            "matched_sequence": ref,
            "start_index": start_idx,
            "end_index": end_idx,
            "recent_action": ref
        }
        self.matched_sequences.append(match_info)
        ref_key = tuple(ref)
        if ref_key not in self.matched_patterns_set:
            self.matched_patterns_set.add(ref_key)
            self.matched_sequences_unique.append(match_info)

    def check_for_match(self, reference_lists):
        """
        Given the most recent elements and the reference lists,
        checks if the tail of 'recent_elements' matches any of the reference lists.
        """
        for ref in reference_lists:
            match_length = len(ref)
            if len(self.recent_actions) >= match_length:
                if self.recent_actions[-match_length:] == ref:
                    end_index = self.global_index
                    start_index = end_index - match_length + 1

                    # Store match info
                    match_info = {
                        "matched_sequence": ref,
                        "start_index": start_index,
                        "end_index": end_index,
                        "recent_action": self.recent_actions[-match_length:]
                    }

                    self.matched_sequences.append(match_info)

                    # print(f"Match found for sequence: {ref} — Recent stream: {self.recent_actions}") # debug
                    # print(f"Match found at index: {start_index} to {end_index}")  # ,debug, Show the index of the match

    def check_for_unique_match(self, reference_lists):
        """
        Check for matches and store only the first occurrence of each unique pattern.
        Prevents storing the same matched pattern multiple times, even at different positions.
        """
        if not hasattr(self, 'matched_patterns_set'):
            self.matched_patterns_set = set()

        for ref in reference_lists:
            match_length = len(ref)
            if len(self.recent_actions) >= match_length:
                if self.recent_actions[-match_length:] == ref:
                    ref_key = tuple(ref)  # Unique by pattern only
                    if ref_key not in self.matched_patterns_set:
                        self.matched_patterns_set.add(ref_key)

                        end_index = self.global_index
                        start_index = end_index - match_length + 1

                        match_info = {
                            "matched_sequence": ref,
                            "start_index": start_index,
                            "end_index": end_index,
                            "stream_slice": self.recent_actions[-match_length:]
                        }

                        self.matched_sequences_unique.append(match_info)
                        # print(f"Unique match found: {ref} — Indices [{start_index}:{end_index}]") # debug



    def deduplicate_matches(self):
        """
        Remove duplicate matched sequences based on the matched pattern only.
        Keeps the first occurrence of each unique pattern.
        """
        seen = set()
        unique_matches = []

        for match in self.matched_sequences_unique:
            key = tuple(match["matched_sequence"])
            if key not in seen:
                seen.add(key)
                unique_matches.append(match)

        self.matched_sequences_unique = unique_matches

    def get_matched_sequences_info(self):
        """
        Get the matched sequences.
        :return: List of matched sequences.
        """
        return self.matched_sequences, self.matched_sequences_unique

    def get_matched_sequences(self):
        """
        Get the matched sequences.
        :return: List of matched sequences.
        """

        return [match['matched_sequence'] for match in self.matched_sequences], [match['matched_sequence'] for match in self.matched_sequences_unique]

    def flush(self):
        """
        Flush the recent actions and reset the global index.
        """
        self.matched_sequences = []
        self.recent_actions = []
        self.global_index = -1
        self.matched_sequences_unique = []
        self.unique_matches_set = set()  # Reset the unique matches set
        self.action_sequence_tracker.flush() # Flush the object
        self.action_sequence_tracker = None # empty the object

    def setup_action_sequence_tracker(self, current_action_list):
        """
        Set up the ActionSequenceTracker with the current action list.
        :param current_action_list: List of actions to track.
        """
        self.action_sequence_tracker = ActionSequenceTracker(current_action_list) # object

    def update_action_sequence_tracker(self, use_dual=False):
        """
        Update the ActionSequenceTracker with the detected action sequence.
        IF use_dual is True, use the dual update method for dual rank actions
        :param detected_action_sequence: Detected action sequence to update.
        """
        if self.action_sequence_tracker is not None:
            detected_action_sequence = [match['matched_sequence'] for match in self.matched_sequences_unique]
            # print(f"Detected action sequence: {detected_action_sequence}") # debug
            if use_dual:
                self.action_sequence_tracker.update_dual(detected_action_sequence) # update tracker of dual method
            else:
                self.action_sequence_tracker.update(detected_action_sequence) # update the tracker

        else:
            print("ActionSequenceTracker not initialized. Please call setup_action_sequence_tracker first.")

    def check_percent_done(self):
        """
        Check the percentage of actions done.
        :return: Percentage of actions done.
        """
        reached_threshold = self.action_sequence_tracker.check_percentage_done(threshold=0.6)  # check the percentage done
        print("Reached threshold:", reached_threshold)  # debug
        if reached_threshold:
            print("\n\n############ Action sequence completed 60% or more ################\n\n"
                  "###########################################################################\n\n")  # debug

            return True
        else:
            # print("############ Action sequence not completed ################")
            return False

    def send_to_task_detector(self):
        """
        Send the matched sequences to the task detector.
        """
        # Placeholder for sending data to the task detector
        print("Sending matched sequences to task detector...") #debug
        checklist_done, checklist_not_done = self.action_sequence_tracker.get_result() # Get the result from the tracker




class ActionSequenceTracker:
    def __init__(self, current_action_list):
        """
        Initialize the ActionSequenceTracker class.
        """
        self.current_action_list  = current_action_list[:] # Store the original action list
        self.checklist_not_done = current_action_list[:] # Make a copy of the current action list to avoid modifying the original
        self.checklist_done = [''] * len(current_action_list)  # preserve structure
        self.filter_sequence_actions = []

    def update(self, detected_action_sequence):
        """
        Confirm and process detected action sequences.
        Updates checklist_done and checklist_not_done based on confirmed sequences.

        Logic:
        - Confirm 3-step sequences only if both their sub-pairs exist in 2-step sequences.
        - Flatten confirmed sequences, remove duplicates while preserving order.
        - Update checklist_done and remove from checklist_not_done.
        """
        # Step 0: Filter out previously confirmed actions
        filter_flat = [item for seq in self.filter_sequence_actions for item in seq]
        filter_counts = Counter(filter_flat)

        temp_filtered_checklist = []
        for action in self.checklist_not_done:
            if filter_counts[action] > 0:
                temp_filtered_checklist.append('')
                filter_counts[action] -= 1
            else:
                temp_filtered_checklist.append(action)
        self.checklist_not_done = temp_filtered_checklist
        print("Filtered checklist not done:", self.checklist_not_done)

        # Step 1: Separate 2-step and 3-step sequences
        seq2 = [s for s in detected_action_sequence if len(s) == 2]
        seq3 = [s for s in detected_action_sequence if len(s) == 3]

        # Step 2: Confirm 3-step sequences if sub-pairs are in seq2
        confirmed_sequences = []
        for s3 in seq3:
            if s3[0:2] in seq2 and s3[1:3] in seq2:
                confirmed_sequences.append(s3)

        # Save confirmed
        self.filter_sequence_actions.extend(confirmed_sequences)
        print("filtered sequence actions:", self.filter_sequence_actions)

        # Step 3: Flatten and deduplicate
        detected_flat = [item for seq in confirmed_sequences for item in seq]
        seen = set()
        detected_unique = []
        for action in detected_flat:
            if action not in seen:
                seen.add(action)
                detected_unique.append(action)

        # Step 4: Update checklist_not_done and checklist_done in sync
        match_counter = Counter(detected_unique)
        for i, action in enumerate(self.checklist_not_done):
            if action != '' and match_counter[action] > 0:
                self.checklist_not_done[i] = ''
                if self.checklist_done[i] == '':
                    self.checklist_done[i] = action
                match_counter[action] -= 1

        # Step 5: Summary
        print("Checklist not done:", self.checklist_not_done)
        print("Checklist done:", self.checklist_done)
        self.percentage = self.checklist_done.count('') / len(self.current_action_list)
        print("Percentage done:", (1 - self.percentage) * 100)
        # print("Percentage done:", self.percentage) # debug
        print()

    def flush(self):
        self.current_action_list = self.current_action_list
        self.checklist_not_done = self.checklist_not_done  # Make a copy of the current action list to avoid modifying the original
        self.checklist_done = [''] * len(self.current_action_list)  # preserve structure
        self.filter_sequence_actions = []

    def update_dual(self, detected_action_sequence):
        """
                Confirm and process detected action sequences.
                Updates checklist_done and checklist_not_done based on confirmed sequences.

                Logic:
                - Confirm 3-step sequences only if both their sub-pairs exist in 2-step sequences.
                - Flatten confirmed sequences, remove duplicates while preserving order.
                - Update checklist_done and remove from checklist_not_done.
                """
        # Step 0: Filter out previously confirmed actions
        filter_flat = [item for seq in self.filter_sequence_actions for item in seq]
        filter_counts = Counter(filter_flat)

        temp_filtered_checklist = []
        for action in self.checklist_not_done:
            if filter_counts[action] > 0:
                temp_filtered_checklist.append('')
                filter_counts[action] -= 1
            else:
                temp_filtered_checklist.append(action)
        self.checklist_not_done = temp_filtered_checklist
        print("Filtered checklist not done:", self.checklist_not_done)

        # Step 1: Separate 2-step and 3-step sequences
        seq2 = [s for s in detected_action_sequence if len(s) == 2]
        seq3 = [s for s in detected_action_sequence if len(s) == 3]

        # Step 2: Confirm 3-step sequences if sub-pairs are in seq2
        confirmed_sequences = seq2 + [
            s3 for s3 in seq3 if s3[0:2] in seq2 and s3[1:3] in seq2
        ]

        # Save confirmed
        self.filter_sequence_actions.extend(confirmed_sequences)
        print("filtered sequence actions:", self.filter_sequence_actions)

        # Step 3: Flatten and deduplicate
        detected_flat = [item for seq in confirmed_sequences for item in seq]
        seen = set()
        detected_unique = []
        for action in detected_flat:
            if action not in seen:
                seen.add(action)
                detected_unique.append(action)

        # Step 4: Update checklist_not_done and checklist_done in sync
        match_counter = Counter(detected_unique)
        for i, action in enumerate(self.checklist_not_done):
            if action != '' and match_counter[action] > 0:
                self.checklist_not_done[i] = ''
                if self.checklist_done[i] == '':
                    self.checklist_done[i] = action
                match_counter[action] -= 1

        # Step 5: Summary
        print("Checklist not done:", self.checklist_not_done)
        print("Checklist done:", self.checklist_done)
        self.percentage = self.checklist_done.count('') / len(self.current_action_list)
        print("Percentage done:", (1 - self.percentage) * 100)
        # print("Percentage done:", self.percentage) # debug
        print()


    def check_percentage_done(self, threshold=0.6):
        """
        Check the percentage of actions done.
        :return: Percentage of actions done.
        """
        if 1 - self.percentage >= threshold:
            return True
        else:
            return False

    def get_result(self):
        return self.checklist_done, self.checklist_not_done

if __name__ == "__main__":
    # task list
    task_list = tracker.TaskList(task_lists_dir='../task_lists/Task_list_1.json')  # create object
    task_list.create()  # Generate the task list
    task_list.check_off_task_list('Pick up and place', delete_key=False)  # Example task name done, delete_key=True will remove the task from the not done list
    task_list.get_remaining_task_list()  # UPDATE all changes, can also get the remaining task list
    current_task, current_instruction = task_list.get_current_task()
    current_action_list = task_list.get_current_action_list()
    print(f'Current task: {current_task}')  # Get the current task
    print(f'Current instruction: {current_instruction}')  # Get the current task
    print(f'Current action list: {current_action_list}')  # Get the current task

    # create sequence references
    action_sequence_detector = ActionSequenceDetector()
    # current_action_list = ["Reach", "Grasp", "Move", "Position", "Apply Pressure"] # example sequence
    # window_size_2, window_size_3, _ = action_sequence_detector.get_sequence(current_action_list)
    # print(f"Window size 2: {window_size_2}") # debug, Reference list for matching
    # print(f"Window size 3: {window_size_3}") # debug, Reference list for matching
    # Combine the two lists for matching
    # reference_lists = window_size_2 + window_size_3
    _, _, reference_lists = action_sequence_detector.get_sequence(current_action_list)
    print(f"Reference lists: {reference_lists}")  # Reference list for matching

    # create action sequence tracker object
    action_sequence_detector.setup_action_sequence_tracker(current_action_list)

    # Example receiving data stream
    """
    AFTER ACTION CHANGE FILTER NONE FLAT
    Rank 1: ['Reach', 'Grasp', 'Move', 'Reach', 'Grasp', 'Release', 'Grasp', 'Position', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move']
    Rank 2: ['Apply Pressure', 'Move', 'Position', 'Reach', 'Release', 'Grasp', 'Position', 'Move', 'Position', 'Reach', 'Grasp', 'Move', 'Release', 'Apply Pressure', 'Grasp', 'Apply Pressure', 'Grasp', 'Position', 'Release', 'Move', 'Reach', 'Apply Pressure', 'Position', 'Apply Pressure', 'Release', 'Position']
    AFTER ACTION CHANGE FILTER TIME FLAT
    Rank 1: ['Reach', 'Grasp', 'Move', 'Reach', 'Grasp', 'Release', 'Grasp', 'Position', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move']
    Rank 2: ['Apply Pressure', 'Move', 'Position', 'Reach', 'Release', 'Grasp', 'Position', 'Move', 'Position', 'Reach', 'Grasp', 'Move', 'Release', 'Apply Pressure', 'Grasp', 'Apply Pressure', 'Grasp', 'Position', 'Release', 'Move', 'Reach', 'Apply Pressure', 'Position', 'Apply Pressure', 'Release', 'Position']

    """
    rank_1 = ['Reach', 'Grasp', 'Move', 'Reach', 'Grasp', 'Release', 'Grasp', 'Position', 'Release',
                            'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move',
                            'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move']

    # in client, it will not be a loop, but single action at a time
    for action in rank_1:
        print(f"New action: {action}") #debug
        action_sequence_detector.process_action_stream(action, reference_lists)
        # time.sleep(0.5)  # Simulate delay between actions (optional)
        action_sequence_detector.update_action_sequence_tracker() # update the action sequence tracker
        reached_threshold = action_sequence_detector.check_percent_done()  # check the percentage done
        if reached_threshold:
            action_sequence_detector.send_to_task_detector()
            break



    # TESTING DUAL RANK
    print("\n\n DUAL RANK \n##########################################################################")

    rank_2 = ['Move', 'Reach', 'Move', 'Position', 'Grasp', 'Release', 'Grasp', 'Position', 'Release',
                            'Reach', 'Grasp', 'Move', 'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move',
                            'Position', 'Move', 'Release', 'Reach', 'Grasp', 'Move', 'Position', 'Move']
    # task list
    task_list = tracker.TaskList(task_lists_dir='../task_lists/Task_list_1.json')  # create object
    task_list.create()  # Generate the task list
    # task_list.check_off_task_list('Pick up and place',delete_key=False)  # Example task name done, delete_key=True will remove the task from the not done list
    task_list.get_remaining_task_list()  # UPDATE all changes, can also get the remaining task list
    current_task, current_instruction = task_list.get_current_task()
    current_action_list = task_list.get_current_action_list()
    print(f'Current task: {current_task}')  # Get the current task
    print(f'Current instruction: {current_instruction}')  # Get the current task
    print(f'Current action list: {current_action_list}')  # Get the current task

    # create sequence references
    action_sequence_detector = ActionSequenceDetector()
    _, _, reference_lists = action_sequence_detector.get_sequence(current_action_list)
    print(f"Reference lists: {reference_lists}")  # Reference list for matching

    # create action sequence tracker object
    action_sequence_detector.setup_action_sequence_tracker(current_action_list)

    for action_1, action_2 in zip(rank_1, rank_2):
        print(f"New action: {action_1} and {action_2}") #debug
        action_sequence_detector.process_action_stream_dual(action_1, action_2, reference_lists)
        # time.sleep(0.5)  # Simulate delay between actions (optional)
        action_sequence_detector.update_action_sequence_tracker(use_dual=True) # update the action sequence tracker, activate dual method
        reached_threshold = action_sequence_detector.check_percent_done()  # check the percentage done
        if reached_threshold:
            action_sequence_detector.send_to_task_detector()
            break


    print()
    print()
    print("IGNORE THIS, THIS IS FOR DEBUGGING PURPOSES ONLY")
    print()

    # Get matched sequences
    matched_sequences, matched_sequences_unique = action_sequence_detector.get_matched_sequences()
    print(f"Matched sequences: {matched_sequences}")  # Show the matched sequences
    print(f"Matched sequences unique: {matched_sequences_unique}")  # Show the matched sequences
    matched_sequences_info, matched_sequences_unique_info = action_sequence_detector.get_matched_sequences_info()
    print(f"Matched sequences info: {matched_sequences_info}")  # Show the matched sequences
    print(f"Matched sequences unique info: {matched_sequences_unique_info}")  # Show the matched sequences

    # # Remove duplicates
    # action_sequence_detector.deduplicate_matches()
    # # Get matched sequences
    # matched_sequences, matched_sequences_unique = action_sequence_detector.get_matched_sequences()
    # print(f"Matched sequences: {matched_sequences}")  # Show the matched sequences
    # print(f"Matched sequences unique: {matched_sequences_unique}")  # Show the matched sequences