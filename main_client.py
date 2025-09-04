import time


from ProgressDetection.Task_List_Generator import class_Task_List_Generator_V5_CLIENT as reciever
import threading
from collections import Counter
from ProgressDetection.Filter import filter
from ProgressDetection.Buffer_and_Seperator import class_Buffer_and_Seperator as bas
from ProgressDetection.Hidden_Markov_Model import class_HMM_V1 as hmm
from ProgressDetection.LSTM import class_LSTM_V1_GPU as lstm
from ProgressDetection.Hidden_Markov_Model.class_HMM_V1 import TaskPredictor
from ProgressDetection import class_Sequence_Detector_Handler as handler
from ProgressDetection.task_lists import class_Task_List_Tracker as tracker
from ProgressDetection.sequence_detection import class_Actions_of_Task_Sequence_Detector as sequence_detector


if __name__ == '__main__':
    # RECEIVER / CLIENT
    client = reciever.TaskDistributionClient(show_debug=False)
    # thread = threading.Thread(target=client.run)  # Only runs the client logic withhout live plot
    thread = threading.Thread(target=client.run_with_live_plot)  # Runs the client logic with live plot
    thread.start()

    # FILTER
    filter_data = filter.FilterData()
    # BUFFER AND SEPERATOR BY NONE
    splitter = bas.TriggeredWindowSplitterByNone()
    # BUFFER AND SEPERATOR BY TIME
    splitter_2 = bas.TriggeredWindowSplitterByTime(fps=1, duration_seconds=3)  # FPS must match the FPS of the data stream
    # LSTM MODEL / SEQUENCE DETECTOR
    lstm_model_path = f'Model/LSTM/LSTM_model'
    model = lstm.TaskClassifier.load_model(lstm_model_path)  # loaded model/classifier
    lstm.TaskClassifier.show_debug = False # Turn debugging off for the LSTM model
    # HIDDEN MARKOV MODEL / SEQUENCE DETECTOR
    hmm_model_path = f'Model/HMM/trained_hmm_model_LRMulti.joblib'
    loaded_predictor = TaskPredictor.load(hmm_model_path, task_list_path='task_lists/Task_list_1.json')

    # SEQUENCE DETECTOR HANDLER / SEQUENCE DETECTOR / TO RUN AS THREAD AND NOT BLOCK THE MAIN PROCESS
    predictor = handler.PredictionThreadManager(model, loaded_predictor)
    predictor.start()


    # TASK LIST TRACKER
    task_list = tracker.TaskList(task_lists_dir='task_lists/Task_list_1.json') # create object
    task_list.create()  # Generate the task list
    # task_list.show_current_task_list()  # Show the current task list
    # task_list.show_size_of_task_list()  # Show the size of the task list

    # SEQUENCE REFERENCE
    action_sequence_detector = sequence_detector.ActionSequenceDetector()


    # delay before predicting the sequence
    count = 0




    # Using triggered function to get the data stream
    # Define the callback function
    def handle_new_frame(frame):
        global count # for delay
        # FILTER
        filter_data.rank_sort_big_list(client.get_current_list())
        rank_1, rank_2, rank_3 = filter_data.get()
        # print()
        # print("CONFIDENCE LEVEL FILTERED DATA STREAM:")
        print("Rank 1:", rank_1)
        print("Rank 2:", rank_2)
        # print("Rank 3:", rank_3)
        # print()
        filter_data.flush()

        # BUFFER AND SEPERATOR BY NONE
        splitter.separate(rank_1)
        rank_1_compiled_none, rank_1_compiled_clean_none = splitter.get()
        splitter.flush()  # Flush the compiled actions
        splitter.separate(rank_2)
        rank_2_compiled_none, rank_2_compiled_clean_none = splitter.get()
        splitter.flush()  # Flush the compiled actions
        splitter.separate(rank_3)
        rank_3_compiled_none, rank_3_compiled_clean_none = splitter.get()
        splitter.flush()  # Flush the compiled actions
        # print("NONE CLASS DATA BATCHES")
        # print("Rank 1:", rank_1_compiled_clean_none)
        # print("Rank 2:", rank_2_compiled_clean_none)
        # print("Rank 3:", rank_3_compiled_clean_none)
        # print("Rank 1 Size:", len(rank_1_compiled_clean_none))
        # print("Rank 2 Size:", len(rank_2_compiled_clean_none))
        # print("Rank 3 Size:", len(rank_3_compiled_clean_none))
        # print()


        # BUFFER AND SEPERATOR BY TIME
        splitter_2.separate(rank_1)
        rank_1_compiled_time, rank_1_compiled_clean_time = splitter_2.get()
        splitter_2.flush()  # Flush the compiled actions
        splitter_2.separate(rank_2)
        rank_2_compiled_time, rank_2_compiled_clean_time = splitter_2.get()
        splitter_2.flush()  # Flush the compiled actions
        splitter_2.separate(rank_3)
        rank_3_compiled_time, rank_3_compiled_clean_time = splitter_2.get()
        splitter_2.flush()  # Flush the compiled actions
        # print("TIME CLASS DATA BATCHES")
        # print("Rank 1:", rank_1_compiled_clean_time)
        # print("Rank 2:", rank_2_compiled_clean_time)
        # print("Rank 3:", rank_3_compiled_clean_time)
        # print("Rank 1 Size:", len(rank_1_compiled_clean_time))
        # print("Rank 2 Size:", len(rank_2_compiled_clean_time))
        # print("Rank 3 Size:", len(rank_3_compiled_clean_time))
        # print()

        # AFTER ACTION CHANGE FILTER NONE
        rank_1_compiled_clean = filter_data.action_change_filter(rank_1_compiled_clean_none)
        rank_2_compiled_clean = filter_data.action_change_filter(rank_2_compiled_clean_none)
        rank_3_compiled_clean = filter_data.action_change_filter(rank_3_compiled_clean_none)
        # print("AFTER ACTION CHANGE FILTER NONE")
        # print("Rank 1:", rank_1_compiled_clean)
        # print("Rank 2:", rank_2_compiled_clean)
        # print("Rank 3:", rank_3_compiled_clean)
        # print()

        # AFTER ACTION CHANGE FILTER TIME
        rank_1_compiled_change_time = filter_data.action_change_filter(rank_1_compiled_clean_time)
        rank_2_compiled_change_time = filter_data.action_change_filter(rank_2_compiled_clean_time)
        rank_3_compiled_change_time = filter_data.action_change_filter(rank_3_compiled_clean_time)
        # print("AFTER ACTION CHANGE FILTER TIME")
        # print("Rank 1:", rank_1_compiled_change_time)
        # print("Rank 2:", rank_2_compiled_change_time)
        # print("Rank 3:", rank_3_compiled_change_time)
        # print()

        # AFTER ACTION CHANGE FILTER NONE FLAT
        rank_1_compiled_change_none_flat = filter_data.action_change_filter_flat(rank_1_compiled_clean_none)
        rank_2_compiled_change_none_flat = filter_data.action_change_filter_flat(rank_2_compiled_clean_none)
        rank_3_compiled_change_none_flat = filter_data.action_change_filter_flat(rank_3_compiled_clean_none)
        # print("AFTER ACTION CHANGE FILTER NONE FLAT")
        # print("Rank 1:", rank_1_compiled_change_none_flat)
        # print("Rank 2:", rank_2_compiled_change_none_flat)
        # print("Rank 3:", rank_3_compiled_change_none_flat)
        # print()

        # AFTER ACTION CHANGE FILTER TIME FLAT
        rank_1_compiled_change_time_flat = filter_data.action_change_filter_flat(rank_1_compiled_clean_time)
        rank_2_compiled_change_time_flat = filter_data.action_change_filter_flat(rank_2_compiled_clean_time)
        rank_3_compiled_change_time_flat = filter_data.action_change_filter_flat(rank_3_compiled_clean_time)
        # print("AFTER ACTION CHANGE FILTER TIME FLAT")
        # print("Rank 1:", rank_1_compiled_change_time_flat)
        # print("Rank 2:", rank_2_compiled_change_time_flat)
        # print("Rank 3:", rank_3_compiled_change_time_flat)
        print()

        # GETTING THE TASK LIST
        current_task, current_instruction = task_list.get_current_task()# Get the current task
        current_action_list = task_list.get_current_action_list()
        # print(f'Current task: {current_task}')# Debug
        # print(f'Current instruction: {current_instruction}')  # Get the current task
        # print(f'Current action list: {current_action_list}')  # Get the current task

        ###################################
        # SEQUENCE REFERENCE
        # window_size_2, window_size_3 = action_sequence_detector.get_sequence(current_action_list)
        # print(f"Window size 2: {window_size_2}")  # Reference list for matching
        # print(f"Window size 3: {window_size_3}")  # Reference list for matching
        # # Combine the two lists for matching
        # reference_lists = window_size_2 + window_size_3
        # print(f"Reference lists: {reference_lists}")  # Reference list for matching

        # # SEQUENCE MATCHING OF NONE FLAT
        # for action in rank_1_compiled_change_none_flat:
        #     # print(f"New action: {action}") #debug
        #     action_sequence_detector.process_action_stream(action, reference_lists)
        #
        # matched_sequences, matched_sequences_unique = action_sequence_detector.get_matched_sequences()
        # print(f"Matched sequences: {matched_sequences}")  # Show the matched sequences
        # print(f"Matched sequences unique: {matched_sequences_unique}")  # Show the matched sequences
        #################################
        count += 1
        if count > 10:
            if rank_1_compiled_clean_none != []:
                # predictor.enqueue(rank_1_compiled_clean_time[-1]) # Predict the current Task using all the models, LSTM and HMM

                """
                # print(f'rank_1_compiled_clean_none: {rank_1_compiled_clean_none[-1]}') # Debug
                # LSTM MODEL / SEQUENCE DETECTOR / WITH NONE BATCH
                prediction, confidence = model.predict(rank_1_compiled_clean_none[-1])  # Using trained model
                print(f"Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # LSTM MODEL / SEQUENCE DETECTOR / WITH TIME BATCH
                prediction, confidence = model.predict(rank_1_compiled_clean_time[-1])
                print(f"Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # HIDDEN MARKOV MODEL / SEQUENCE DETECTOR / WITH NONE BATCh
                prediction = loaded_predictor.predict(rank_1_compiled_clean_time[-1])
                print("Predicted tasks:", prediction)
                
                """

            else:
                pass
        else:
            pass




    # Attach the callback
    client.on_frame_received = handle_new_frame


"""
    # Example of getting the data stream
    time.sleep(5)
    temp = client.get_current_list()
    print()
    print(f'[CLIENT] Current list: {temp}')
    # len of current list
    print(f'[CLIENT] Length of current list: {len(temp)}')
    print()

    time.sleep(5)  # Wait for 5 seconds to let the client receive some data

    temp = client.get_current_list()
    print()
    print(f'[CLIENT] Current list: {temp}')
    # len of current list
    print(f'[CLIENT] Length of current list: {len(temp)}')
    print()
    """

"""
            # Using while loop to get the data stream
            filter_data = filter.FilterData()
            while True:
                time.sleep(1)
                filter_data.rank_sort_big_list(client.get_current_list())
                rank_1, rank_2, rank_3 = filter_data.get()
                print()
                print("CONFIDENCE LEVEL FILTERED DATA STREAM:")
                print("Rank 1:", rank_1)
                print("Rank 2:", rank_2)
                print("Rank 3:", rank_3)
                print()
                filter_data.flush() # Flush the ranks
            """








