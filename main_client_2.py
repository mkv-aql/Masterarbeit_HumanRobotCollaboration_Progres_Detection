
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
    FPS = 15  # Frames per second of the data stream, must match the FPS of the data stream
    # RECEIVER / CLIENT
    client = reciever.TaskDistributionClient(show_debug=False)
    # thread = threading.Thread(target=client.run)  # Only runs the client logic withhout live plot
    thread = threading.Thread(target=client.run_with_live_plot)  # Runs the client logic with live plot
    thread.start()

    # FILTER
    filter_data = filter.FilterData()
    filter_data_for_smoothing_rank_1 = filter.FilterData()  # For smoothing filter of rank_1
    filter_data_for_smoothing_rank_2 = filter.FilterData()  # For smoothing filter of rank_2
    # BUFFER AND SEPERATOR BY NONE
    splitter_by_none = bas.TriggeredWindowSplitterByNone()
    # BUFFER AND SEPERATOR BY TIME
    splitter_by_time = bas.TriggeredWindowSplitterByTime(fps=FPS, duration_seconds=1)  # FPS must match the FPS of the data stream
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
    current_task, current_instruction = task_list.get_current_task()
    current_action_list = task_list.get_current_action_list()
    # print("current task:", current_task)  # debug

    # SEQUENCE REFERENCE
    action_sequence_detector = sequence_detector.ActionSequenceDetector()
    _, _, reference_lists = action_sequence_detector.get_sequence(current_action_list)
    print(f"Reference lists: {reference_lists}")  # Reference list for matching
    action_sequence_detector.setup_action_sequence_tracker(current_action_list) # create action sequence tracker object


    # delay before predicting the sequence
    count = 0
    


    start_time = time.time()
    last_trigger = start_time

    def reached_threshold_rigger():
        global current_task, current_instruction, current_action_list, count, action_sequence_detector, reference_lists, rank_1_latest_actions, rank_2_latest_actions
        print("rank 1 latest actions:", rank_1_latest_actions)  # Debug
        # print("rank 2 latest actions:", rank_2_latest_actions)  # Debug
        predictor.enqueue(rank_1_latest_actions)  # Predict the current Task using all the models, LSTM and HMM
        action_sequence_detector.send_to_task_detector()
        # trigger rank flush
        # print("Reached threshold")  # Debug
        filter_data.flush()  # Flush the compiled actions after reaching the threshold
        action_sequence_detector.flush()
        task_list.check_off_task_list(current_task, delete_key=False)  # Check off the task

        # Reset all
        count = 0  # reset the count
        current_task, current_instruction = task_list.get_current_task()
        current_action_list = task_list.get_current_action_list()
        action_sequence_detector = sequence_detector.ActionSequenceDetector()
        _, _, reference_lists = action_sequence_detector.get_sequence(current_action_list)
        print(f"Reference lists: {reference_lists}")  # Reference list for matching
        action_sequence_detector.setup_action_sequence_tracker(
            current_action_list)  # create action sequence tracker object

        filter_data_for_smoothing_rank_1.flush()
        filter_data_for_smoothing_rank_2.flush()  # Flush the filtered actions for smoothing



    # Using triggered function to get the data stream
    # Define the callback function
    def handle_new_frame(frame):

        global count # for delay
        global FPS
        global reference_lists
        global current_action_list
        global rank_1_latest_actions, rank_2_latest_actions

        # FILTER
        # filter_data.rank_sort_big_list(client.get_current_list()) # Continuously sort the data stream

        # print("get current list", client.get_current_list()) # debug
        # print("len get current list", len(client.get_current_list())) # debug
        print("last get current list", client.get_current_list()[-1]) # debug

        filter_data.rank_sort(client.get_current_list()[-1]) # Sort only the last frame
        rank_1, rank_2, rank_3 = filter_data.get()
        # print("len Rank 1:", len(rank_1))
        # print("len Rank 2:", len(rank_2))
        # print()
        # print("CONFIDENCE LEVEL FILTERED DATA STREAM:")
        print("Rank 1:", rank_1)
        print("Rank 2:", rank_2)
        # print("Rank 3:", rank_3)
        # print()
        # filter_data.flush()

        # BUFFER AND SEPERATOR BY NONE
        splitter_by_none.separate(rank_1)
        rank_1_compiled_none, rank_1_compiled_clean_none = splitter_by_none.get()
        splitter_by_none.flush()  # Flush the compiled actions
        splitter_by_none.separate(rank_2)
        rank_2_compiled_none, rank_2_compiled_clean_none = splitter_by_none.get()
        splitter_by_none.flush()  # Flush the compiled actions
        splitter_by_none.separate(rank_3)
        rank_3_compiled_none, rank_3_compiled_clean_none = splitter_by_none.get()
        splitter_by_none.flush()  # Flush the compiled actions
        # print("NONE CLASS DATA BATCHES")
        print("Rank 1 none:", rank_1_compiled_clean_none)
        print("Rank 2 none:", rank_2_compiled_clean_none)
        # print("Rank 3:", rank_3_compiled_clean_none)
        # print("Rank 1 Size:", len(rank_1_compiled_clean_none))
        # print("Rank 2 Size:", len(rank_2_compiled_clean_none))
        # print("Rank 3 Size:", len(rank_3_compiled_clean_none))
        # print()


        # BUFFER AND SEPERATOR BY TIME
        splitter_by_time.separate(rank_1)
        rank_1_latest_actions,rank_1_compiled_time, rank_1_compiled_clean_time = splitter_by_time.get()
        splitter_by_time.flush()  # Flush the compiled actions
        splitter_by_time.separate(rank_2)
        rank_2_latest_actions, rank_2_compiled_time, rank_2_compiled_clean_time = splitter_by_time.get()
        splitter_by_time.flush()  # Flush the compiled actions
        splitter_by_time.separate(rank_3)
        rank_3_latest_actions, rank_3_compiled_time, rank_3_compiled_clean_time = splitter_by_time.get()
        splitter_by_time.flush()  # Flush the compiled actions
        # print("TIME CLASS DATA BATCHES")
        print("Rank 1 time:", rank_1_compiled_clean_time)
        print("Rank 2 time:", rank_2_compiled_clean_time)
        # print("Rank 3:", rank_3_compiled_clean_time)
        # print("Rank 1 Size:", len(rank_1_compiled_clean_time))
        # print("Rank 2 Size:", len(rank_2_compiled_clean_time))
        # print("Rank 3 Size:", len(rank_3_compiled_clean_time))
        # print("Rank 1 latest actions time:", rank_1_latest_actions)
        print("Length Rank 1 latest actions time:", len(rank_1_latest_actions))
        # print("Rank 2 latest actions time:", rank_2_latest_actions)
        # print("Length Rank 2 latest actions time:", len(rank_2_latest_actions))

        # SMOOTHING FILTER
        if rank_1_latest_actions == [] or rank_2_latest_actions == []:
            pass
        else:
            count_1 = Counter(rank_1_latest_actions)
            count_2 = Counter(rank_2_latest_actions)
            # count_1['None'] = count_1['None'] // 2
            # count_2['None'] = count_2['None'] // 2  # Adjust the 'None' action to be fair by dividing the count by no_of_none_actions from simulator
            most_common_1 = count_1.most_common(2)[0][0]  # Get top 2, [0] for highest in the list, [0] of ('action', N count) = 'action'. [1][0] = second highest action
            most_common_2 = count_2.most_common(2)[0][0]  # Get top 2, [0] for highest in the list, [0] of ('action', N count) = 'action'. [1][0] = second highest action
            # voted_results.append(most_common)
            print(f"Voted Action Rank 1: {most_common_1}")
            print(f"Voted Action Rank 2: {most_common_2}")

        # SEND SMOOTHING FILTERED DATA TO ACTION CHANGE FILTER
            len_before_get_filtered_actions = len(filter_data_for_smoothing_rank_1.get_filtered_actions())
            filter_data_for_smoothing_rank_1.single_action_change_filter(most_common_1)
            filter_data_for_smoothing_rank_2.single_action_change_filter(most_common_2)
            print(f"Filtered Action Rank 1: {filter_data_for_smoothing_rank_1.get_filtered_actions()}")
            print(f"Filtered Action Rank 2: {filter_data_for_smoothing_rank_2.get_filtered_actions()}")
            len_after_get_filtered_actions = len(filter_data_for_smoothing_rank_1.get_filtered_actions())


        # ACTION SEQUENCE TRACKER SINGLE ACTION
        #     if len_before_get_filtered_actions == len_after_get_filtered_actions:
        #         pass
        #     else:
        #         action_sequence_detector.process_action_stream(filter_data_for_smoothing_rank_1.get_filtered_actions()[-1], reference_lists)
        #         action_sequence_detector.update_action_sequence_tracker()  # update the action sequence tracker
        #         reached_threshold = action_sequence_detector.check_percent_done()  # check the percentage done
        #         if reached_threshold:
        #             action_sequence_detector.send_to_task_detector()
        #             # trigger rank flush
        #             # print("Reached threshold")  # Debug
        #             filter_data.flush() # Flush the compiled actions after reaching the threshold

        # ACTION SEQUENCE TRACKER DUAL ACTION
            if len_before_get_filtered_actions == len_after_get_filtered_actions:
                pass
            else:
                action_sequence_detector.process_action_stream_dual(filter_data_for_smoothing_rank_1.get_filtered_actions()[-1],
                                                                    filter_data_for_smoothing_rank_2.get_filtered_actions()[-1] ,
                                                                    reference_lists)
                action_sequence_detector.update_action_sequence_tracker(use_dual=True)  # update the action sequence tracker, activate dual method
                reached_threshold = action_sequence_detector.check_percent_done()  # check the percentage done
                if reached_threshold:
                    # action_sequence_detector.send_to_task_detector()
                    # # trigger rank flush
                    # # print("Reached threshold")  # Debug
                    # filter_data.flush() # Flush the compiled actions after reaching the threshold
                    # action_sequence_detector.flush()
                    # task_list.check_off_task_list('Pick up and place', delete_key=False) # Check off the task

                    reached_threshold_rigger()  # Trigger the reached threshold function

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
        # print()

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
            # filter_data.flush() # Flush the compiled actions, to clear the buffer and maintain performance
            # count = 0 # reset the count
            if rank_1_compiled_clean_none != []:
                # predictor.enqueue(rank_1_compiled_clean_time[-1]) # Predict the current Task using all the models, LSTM and HMM
                predictor.enqueue(rank_1_latest_actions) # Predict the current Task using all the models, LSTM and HMM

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

