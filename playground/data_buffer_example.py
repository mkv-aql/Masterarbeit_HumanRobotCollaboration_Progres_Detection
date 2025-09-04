__author__ = 'mkv-aql'
from collections import deque

class OverlappingStreamBuffer:
    def __init__(self, window_size, step_size):
        self.window_size = window_size
        self.step_size = step_size
        self.buffer = deque(maxlen=window_size)
        self.counter = 0

    def add_data_overlapping(self, data_point):
        self.buffer.append(data_point)
        if len(self.buffer) == self.window_size:
            self.counter += 1
            # Process the buffer when it reaches the window size
            if self.counter % self.step_size == 0:
                self.process_window()

    def process_window(self):
        print(f"Processing window: {list(self.buffer)}")


class NonOverlappingStreamBuffer:
    def __init__(self, chunk_size):
        self.chunk_size = chunk_size
        self.buffer = deque()

    def add_data_non_overlapping(self, data_point):
        self.buffer.append(data_point)
        if len(self.buffer) >= self.chunk_size:
            self.process_chunk()

    def process_chunk(self):
        chunk = list(self.buffer)[:self.chunk_size]
        print(f"Processing chunk: {chunk}")
        # clear the processed chunk from the buffer
        self.buffer = deque(list(self.buffer)[self.chunk_size:])

class TriggeredWindowSplitter:
    def __init__(self):
        # Holds the current segment of values
        self.current_window = []

    def add_data(self, data_point):
        # Add each data point to the current window
        self.current_window.append(data_point)

        # If the point is a non-zero multiple of 3 or 7, it's a trigger
        if data_point != 0 and (data_point % 3 == 0 or data_point % 7 == 0):
            reason = []
            if data_point % 3 == 0:
                reason.append("multiple of 3")
            if data_point % 7 == 0:
                reason.append("multiple of 7")
            print(f"Trigger at {data_point} ({' and '.join(reason)}): closing window → {self.current_window}")
            self.process_window()
            self.current_window = []

    def process_window(self):
        # This is your processing logic – replace with your own as needed
        print(f"Processed window: {self.current_window}")


# Example usage
buffer = OverlappingStreamBuffer(window_size=5, step_size=1)

# Simulate streaming data
for i in range(15):
    buffer.add_data_overlapping(i)
print()
buffer_2 = NonOverlappingStreamBuffer(chunk_size=5)

for i in range(15):
    buffer_2.add_data_non_overlapping(i)
print()
buffer_3 = TriggeredWindowSplitter()
for i in range(30):
    buffer_3.add_data(i)

