# Full working implementation of EnhancedActionSequenceDetector with streaming support

from collections import Counter

class ActionSequenceTracker:
    def __init__(self, current_action_list):
        self.current_action_list = current_action_list[:]
        self.checklist_not_done = current_action_list[:]
        self.checklist_done = [''] * len(current_action_list)
        self.filter_sequence_actions = []

    def update(self, detected_action_sequence):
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

        seq2 = [s for s in detected_action_sequence if len(s) == 2]
        seq3 = [s for s in detected_action_sequence if len(s) == 3]
        confirmed_sequences = seq2 + [
            s3 for s3 in seq3 if s3[0:2] in seq2 and s3[1:3] in seq2
        ]
        self.filter_sequence_actions.extend(confirmed_sequences)

        detected_flat = [item for seq in confirmed_sequences for item in seq]
        seen = set()
        detected_unique = []
        for action in detected_flat:
            if action not in seen:
                seen.add(action)
                detected_unique.append(action)

        match_counter = Counter(detected_unique)
        for i, action in enumerate(self.checklist_not_done):
            if action != '' and match_counter[action] > 0:
                self.checklist_not_done[i] = ''
                if self.checklist_done[i] == '':
                    self.checklist_done[i] = action
                match_counter[action] -= 1

        self.percentage = self.checklist_done.count('') / len(self.current_action_list)



class EnhancedActionSequenceDetector:
    def __init__(self):
        self.window_size_2 = []
        self.window_size_3 = []
        self.recent_actions = []
        self.max_sequence_length = 0
        self.global_index = -1
        self.matched_sequences = []
        self.matched_sequences_unique = []
        self.matched_patterns_set = set()
        self.action_sequence_tracker = None

    def get_sequence(self, sequence, window_size=None):
        def sliding_window(seq, size):
            return [seq[i:i + size] for i in range(len(seq) - size + 1)]
        if not isinstance(sequence, list): return []
        if window_size: return sliding_window(sequence, window_size)
        self.window_size_2 = sliding_window(sequence, 2)
        self.window_size_3 = sliding_window(sequence, 3)
        self.max_sequence_length = max(len(seq) for seq in self.window_size_2 + self.window_size_3)
        return self.window_size_2, self.window_size_3, self.window_size_2 + self.window_size_3

    def flush(self):
        self.matched_sequences = []
        self.recent_actions = []
        self.global_index = -1
        self.matched_sequences_unique = []
        self.matched_patterns_set = set()

    def process_action_stream_dual(self, action_rank1, action_rank2, reference_lists):
        self.global_index += 1
        self.recent_actions.append(action_rank1)
        if len(self.recent_actions) > self.max_sequence_length:
            self.recent_actions.pop(0)

        for ref in reference_lists:
            ref_len = len(ref)
            if len(self.recent_actions) >= ref_len:
                window = self.recent_actions[-ref_len:]
                if window == ref:
                    self._store_match(ref, self.global_index - ref_len + 1, self.global_index)
                    break
                if window[:-1] == ref[:-1] and action_rank2 == ref[-1]:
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

    def setup_action_sequence_tracker(self, current_action_list):
        self.action_sequence_tracker = ActionSequenceTracker(current_action_list)

    def update_action_sequence_tracker(self):
        if self.action_sequence_tracker:
            detected_action_sequence = [match['matched_sequence'] for match in self.matched_sequences_unique]
            self.action_sequence_tracker.update(detected_action_sequence)

    def get_progress_report(self):
        if self.action_sequence_tracker:
            return {
                "checklist_done": self.action_sequence_tracker.checklist_done,
                "checklist_not_done": self.action_sequence_tracker.checklist_not_done,
                "percentage_done": (1 - self.action_sequence_tracker.percentage) * 100
            }
        return {}

# ---- Example usage with step-by-step output ----

reference_task = ['Reach', 'Grasp', 'Move', 'Position', 'Apply Pressure']
rank_1_stream = ['Reach', 'Grasp', 'Move', 'WrongAction', 'Grasp', 'Release', 'Grasp']
rank_2_stream = ['None', 'None', 'None', 'Position', 'None', 'None', 'None']

detector = EnhancedActionSequenceDetector()
detector.get_sequence(reference_task)
detector.setup_action_sequence_tracker(reference_task)
_, _, reference_lists = detector.get_sequence(reference_task)
print("Reference Lists:", reference_lists)

step_log = []
for act1, act2 in zip(rank_1_stream, rank_2_stream):
    detector.process_action_stream_dual(act1, act2, reference_lists)
    detector.update_action_sequence_tracker()
    report = detector.get_progress_report()
    step_log.append({
        "Step": f"{act1} / {act2}",
        "Checklist Done": report["checklist_done"],
        "Checklist Not Done": report["checklist_not_done"],
        "Progress %": report["percentage_done"]
    })
    print("step_log[-1]", step_log[-1])


