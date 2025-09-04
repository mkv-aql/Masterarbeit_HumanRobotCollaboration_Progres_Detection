
import threading
import queue

class PredictionThreadManager:
    def __init__(self, lstm_model, hmm_model):
        self.lstm_model = lstm_model
        self.hmm_model = hmm_model

        self.queue = queue.Queue()
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._worker, daemon=True)

        # Store latest predictions
        self.latest_lstm_pred = None
        self.latest_lstm_conf = 0.0
        self.latest_hmm_pred = None

    def start(self):
        self.thread.start()
        print("[PREDICTOR] Prediction thread started.")

    def stop(self):
        self.stop_event.set()
        self.thread.join()
        print("[PREDICTOR] Prediction thread stopped.")

    def enqueue(self, sequence):
        self.queue.put(sequence)

    def get(self):
        """Returns the latest predictions."""
        return {
            'lstm': (self.latest_lstm_pred, self.latest_lstm_conf),
            'hmm': self.latest_hmm_pred
        }

    def _worker(self):
        while not self.stop_event.is_set():
            try:
                sequence = self.queue.get(timeout=1)
            except queue.Empty:
                continue

            if not sequence:
                continue

            try:
                # LSTM prediction
                prediction, confidence = self.lstm_model.predict(sequence)
                print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # LSTM prediction with filter
                # prediction, confidence = self.lstm_model.predict_with_filter(sequence, allowed_tasks=["Pick up and place", "Measure distance", "Hammering punch"], min_confidence=0.3)
                # print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # LSTM prediction with filter and confidence boost
                # prediction, confidence = self.lstm_model.predict_with_filter_and_confidence_boost(sequence, allowed_tasks=["Pick up and place", "Measure distance", "Hammering punch"], min_confidence=0.0,
                #                                                                                   boosts={"Pick up and place": 1.8}  # External voting boost, multiply the confidence of the task by 1.8
                #                                                                                     )
                # print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # LSTM prediction with filter and confidence boost
                # prediction, confidence = self.lstm_model.predict_with_filter_and_confidence_boost(sequence,allowed_tasks=None,min_confidence=0.0,boosts={"Pick up and place": 1.8}
                #                                                                                   # External voting boost, multiply the confidence of the task by 1.8
                #                                                                                   )
                # print(f"[LSTM] Predicted task: {prediction}, Confidence: {confidence:.4f}")

                # self.lstm_model.print_all_task_confidences(sequence) # debug, get all confidence levels of whole Task from the LSTM model's predictions

                # HMM prediction
                prediction = self.hmm_model.predict(sequence)
                print(f"[HMM] Predicted tasks: {prediction}")

            except Exception as e:
                print(f"[PREDICTOR] Error during prediction: {e}")
