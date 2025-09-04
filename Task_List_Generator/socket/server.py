__author__ = 'mkv-aql'
import socket
import threading
import time
import json
import random
import sys
import select
from ProgressDetection.Task_List_Generator.socket import settings
from ProgressDetection.Task_List_Generator.socket.class_Task_List_Generator_V4 import TaskDistributionManager

HOST = 'localhost'
PORT = 9999

class TaskStreamer:
    def __init__(self, conn):
        self.conn = conn
        self.stop_event = threading.Event()
        self.thread = None

    def start(self):
        self.stop_event.clear()
        self.thread = threading.Thread(target=self.run)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join()

    def run(self):
        manager = TaskDistributionManager(
            task_list_dir=settings.TASK_LIST_DIR,
            json_name=settings.JSON_NAME,
            no_of_false_actions=settings.NO_OF_FALSE_ACTIONS,
            overlap=settings.OVERLAP,
            noise_probability=settings.NOISE_PROBABILITY,
            normalized=settings.NORMALIZED,
            sequence_randomized=settings.SEQUENCE_RANDOMIZED,
            debugging_enabled=settings.DEBUGGING_ENABLED
        )

        try:
            while not self.stop_event.is_set():
                result_distribution = manager.run(
                    print_steps=settings.PRINT_STEPS,
                    delay=settings.PRINT_STEPS_DELAY
                )
                for elem in result_distribution:
                    if self.stop_event.is_set():
                        break
                    time.sleep(random.choice([1, 2]))
                    self.conn.sendall(json.dumps(elem).encode('utf-8') + b'\n')
        except (ConnectionResetError, BrokenPipeError):
            print("[Server] Client disconnected.")
        except Exception as e:
            print(f"[Server] Error during streaming: {e}")

def handle_client(conn, addr):
    print(f"[Server] Client connected from {addr}")
    streamer = TaskStreamer(conn)
    streamer.start()

    print("[Server] Press 'r' to reset task generator, 'q' to quit.")

    try:
        while True:
            ready, _, _ = select.select([sys.stdin], [], [], 1.0)
            if ready:
                cmd = sys.stdin.readline().strip()
                if cmd == 'r':
                    print("[Server] Restarting task stream...")
                    streamer.stop()
                    streamer = TaskStreamer(conn)
                    streamer.start()
                elif cmd == 'q':
                    print("[Server] Quitting server...")
                    streamer.stop()
                    conn.close()
                    break
    except Exception as e:
        print(f"[Server] Error: {e}")
    finally:
        print("[Server] Connection closed.")

def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(1)
        print(f"[Server] Listening on {HOST}:{PORT}")
        conn, addr = s.accept()
        handle_client(conn, addr)

if __name__ == "__main__":
    run_server()
