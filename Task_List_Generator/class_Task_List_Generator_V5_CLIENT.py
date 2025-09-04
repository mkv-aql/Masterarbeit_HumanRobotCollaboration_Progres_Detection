import socket
import time
import json
import threading
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque

class TaskDistributionClient:
    def __init__(self, host='localhost', port=5005, reconnect_delay=1, show_debug=False):
        # Initialize connection details
        self.host = host
        self.port = port
        self.reconnect_delay = reconnect_delay
        self.show_debug = show_debug

        # To trigger when a new frame is received
        self.on_frame_received = None  # Callback that runs when a new frame is received

        # Internal socket and state
        self.client_socket = None
        self.received_data = []
        self._stop = False

    def connect_to_server(self):
        # Keep trying until connection is successful or stopped
        while not self._stop:
            try:
                # Create a TCP socket
                self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                # Attempt to connect to server
                self.client_socket.connect((self.host, self.port))

                print(f"[CLIENT] Connected to server at {self.host}:{self.port}")
                break
            except ConnectionRefusedError:
                # Retry after short delay if connection fails
                print("[CLIENT] Server not available, retrying...")
                time.sleep(self.reconnect_delay)

    def receive_actions(self):
        buffer = ''

        while not self._stop:
            try:
                # Receive up to 4096 bytes from the socket
                data = self.client_socket.recv(4096)

                if not data:
                    # Connection closed by server
                    print("[CLIENT] Connection closed by server.")
                    break

                # Append new data to the buffer (may contain partial/multiple lines)
                buffer += data.decode('utf-8')

                # Process each full line (delimited by newline '\n')
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)

                    # Parse JSON line into Python object (list of actions)
                    action_list = json.loads(line)

                    # Store received action list
                    self.received_data.append(action_list)

                    if self.show_debug:
                        # Output for monitoring (optional)
                        print("[CLIENT] Received:", action_list) # Debug

                    # Trigger callback (if defined)
                    if self.on_frame_received:
                        self.on_frame_received(action_list) # Triggered when a new frame is received

            except Exception as e:
                # Handle and log unexpected exceptions
                print(f"[CLIENT] Error receiving data: {e}")
                break

    def run(self):
        # Run the two main phases: connect and receive
        self.connect_to_server()
        self.receive_actions()

    def run_with_live_plot(self):
        action_names = ['Reach', 'Grasp', 'Move', 'Release', 'Apply Pressure', 'Position', 'None']
        history_length = 30*5  # 30 FPS for 5 seconds plot size
        action_histories = {action: deque([0] * history_length, maxlen=history_length) for action in action_names}

        fig, ax = plt.subplots()

        # Place window on right side
        # Move the window to a specific screen position (e.g., right side)
        manager = plt.get_current_fig_manager()
        try:
            # This works only if using the TkAgg backend
            manager.window.wm_geometry("+1000+100")  # "+X+Y" → e.g., 1000px from left, 100px from top

            # Keep window always on top
            manager.window.wm_attributes("-topmost", 1)

        except Exception as e:
            print(f"[WARNING] Could not reposition window: {e}")

        lines = {action: ax.plot([], [], label=action)[0] for action in action_names}

        ax.set_xlim(0, history_length - 1 + 5)
        ax.set_ylim(0, 1)
        ax.set_title('Primitive action distribution')
        ax.set_xlabel('Frame')
        ax.set_ylabel('Confidence')
        ax.legend(loc='upper left')
        plt.tight_layout()

        def update_plot(frame):
            # Only update if we have at least one received frame
            if self.received_data:
                latest_frame = self.received_data[-1]

                # Step 1: Set all to 0.0
                current_values = {action: 0.0 for action in action_names}

                # Step 2: Fill in actual detected actions
                for action, confidence in latest_frame:
                    if action in current_values:
                        current_values[action] = confidence

                # Step 3: Append and update lines
                for action in action_names:
                    action_histories[action].append(current_values[action])
                    lines[action].set_data(range(history_length), list(action_histories[action]))

                # Update x-axis to match history buffer
                ax.set_xlim(0, history_length)

            return lines.values()

        # Start network thread
        t = threading.Thread(target=self.run, daemon=True)
        t.start()

        # Start live plot
        ani = animation.FuncAnimation(fig, update_plot, interval=15, blit=True) # interval=100 = 10 FPS, interval=33 = 30 FPS
        plt.show()

    def get_current_list(self):

        return self.received_data


    # Bind the method to your client class
    # TaskDistributionClient.run_with_plot = run_with_live_plot # Already inside of the class, only use if seperated


# Entry point so the script is runnable directly
if __name__ == "__main__":
    client = TaskDistributionClient()

    # Run client logic in a thread so it can be stopped cleanly later
    # thread = threading.Thread(target=client.run) # Only runs the client logic
    thread = threading.Thread(target=client.run_with_live_plot) # Runs the client logic with live plot
    thread.start()

    # Example of getting the data stream and triggering a function with that data
    def do_something_with_data(data):
        print(f"[CLIENT] Triggered with data: {data}")


    # Attach the callback
    client.on_frame_received = do_something_with_data

    try:
        # Keep main thread alive while client thread is running
        while thread.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        # Stop loop and close socket on Ctrl+C
        print("[CLIENT] Stopping...")
        client._stop = True
        if client.client_socket:
            client.client_socket.close()
