__author__ = 'mkv-aql'

import threading

from ProgressDetection.Task_List_Generator import class_Task_List_Generator_V5 as generator
from ProgressDetection.Task_List_Generator import class_Task_List_Generator_V5_CLIENT as reciever
from ProgressDetection.Filter import filter
from ProgressDetection.Buffer_and_Seperator import class_Buffer_and_Seperator as bas
from ProgressDetection.Hidden_Markov_Model import class_HMM_V1 as hmm

if __name__ == '__main__':
    # GENERATOR / SIMULATOR / SERVER
    simulator = generator.TaskDistributionManager(
        task_list_dir="task_lists",
        json_name="Task_list_1.json",
        no_of_false_actions=0,
        no_of_none_actions=0, # TODO: fix me. Completely no human for detection. No human detection is different than not moving at all (not moving still detects all but none is highest)
        overlap=0, # normally 10
        noise_probability=0, # normally 10
        normalized=True,
        sequence_randomized=False,
        debugging_enabled=True,  # Set to True for debugging
        create_repeaters_enabled=True,  # True to enable repeaters
        add_jitters_to_created_repeaters=True,  # True to enable jitters
        frames_per_second=30,  # Set to 30 FPS to mimick the video stream
        time_per_actions=1,  # To simulate the time taken for each action being done
        randomize_time_per_actions_range=0 # Range value to randomize the time taken for each action being done, 0 means no randomization. Ex: 5 means -5 to +5 seconds randomization range.
                                                                  )
    # Running locally
    result_distribution = simulator.run(print_steps=True, delay=0)

    # TODO: Since the actual simulator is continuously running and sending data, must create a sampler and sampling frequency to get the data stream. Create get() to get self.received_data from Client class
    # TODO: OR use the data_buffer_example.py to get data using sliding window
    # TODO: OR get GPT to modify separate() function in class_Buffer_and_Seperator.py to handle an actual data stream

    # FILTER
    filter_data = filter.FilterData()

    filter_data.rank_sort_big_list(result_distribution)
    rank_1, rank_2, rank_3 = filter_data.get()
    print()
    print("CONFIDENCE LEVEL FILTERED DATA STREAM:")
    print("Rank 1:", rank_1)
    print("Rank 2:", rank_2)
    print("Rank 3:", rank_3)
    print()

    # BUFFER AND SEPERATOR BY NONE
    splitter = bas.TriggeredWindowSplitterByNone()
    splitter.separate(rank_1)
    rank_1_compiled_none, rank_1_compiled_clean_none = splitter.get()
    splitter.flush() # Flush the compiled actions
    splitter.separate(rank_2)
    rank_2_compiled_none, rank_2_compiled_clean_none = splitter.get()
    splitter.flush() # Flush the compiled actions
    splitter.separate(rank_3)
    rank_3_compiled_none, rank_3_compiled_clean_none = splitter.get()
    splitter.flush() # Flush the compiled actions
    print("NONE CLASS DATA BATCHES")
    print("Rank 1:", rank_1_compiled_clean_none)
    print("Rank 2:", rank_2_compiled_clean_none)
    print("Rank 3:", rank_3_compiled_clean_none)
    print()

    # BUFFER AND SEPERATOR BY TIME
    splitter_2 = bas.TriggeredWindowSplitterByTime(duration_seconds=3)
    splitter_2.separate(rank_1)
    rank_1_compiled_time, rank_1_compiled_clean_time = splitter_2.get()
    splitter_2.flush() # Flush the compiled actions
    splitter_2.separate(rank_2)
    rank_2_compiled_time, rank_2_compiled_clean_time = splitter_2.get()
    splitter_2.flush() # Flush the compiled actions
    splitter_2.separate(rank_3)
    rank_3_compiled_time, rank_3_compiled_clean_time = splitter_2.get()
    splitter_2.flush() # Flush the compiled actions
    print("TIME CLASS DATA BATCHES")
    print("Rank 1:", rank_1_compiled_clean_time)
    print("Rank 2:", rank_2_compiled_clean_time)
    print("Rank 3:", rank_3_compiled_clean_time)
    print()




    # HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH NONE BATCH
    predictor = hmm.TaskPredictor(task_list_path="task_lists/Task_list_1.json",
        model_type=0)
    print("HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH NONE BATCH")
    print()
    predicted_tasks = predictor.predict(rank_1_compiled_clean_none)
    print("Rank 1 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_2_compiled_clean_none)
    print("Rank 2 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_3_compiled_clean_none)
    print("Rank 3 batch: ", predicted_tasks)
    print()

    # AFTER ACTION CHANGE FILTER
    rank_1_compiled_clean = filter_data.action_change_filter(rank_1_compiled_clean_none)
    rank_2_compiled_clean = filter_data.action_change_filter(rank_2_compiled_clean_none)
    rank_3_compiled_clean = filter_data.action_change_filter(rank_3_compiled_clean_none)
    print("AFTER ACTION CHANGE FILTER")
    print("Rank 1:", rank_1_compiled_clean)
    print("Rank 2:", rank_2_compiled_clean)
    print("Rank 3:", rank_3_compiled_clean)
    print()

    # HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH NONE BATCH + AFTER ACTION CHANGE FILTER
    print()
    print("PREDICTED TASKS USING HIDDEN MARKOV MODEL AFTER ACTION CHANGE FILTER")
    predicted_tasks = predictor.predict(rank_1_compiled_clean)
    print("Rank 1 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_2_compiled_clean)
    print("Rank 2 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_3_compiled_clean)
    print("Rank 3 batch: ", predicted_tasks)
    print()


    # HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH TIME BATCH
    predictor = hmm.TaskPredictor(task_list_path="task_lists/Task_list_1.json",
        model_type=0)
    print("HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH TIME BATCH")
    print()
    predicted_tasks = predictor.predict(rank_1_compiled_clean_time)
    print("Rank 1 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_2_compiled_clean_time)
    print("Rank 2 batch: ", predicted_tasks)
    predicted_tasks = predictor.predict(rank_3_compiled_clean_time)
    print("Rank 3 batch: ", predicted_tasks)

    


















