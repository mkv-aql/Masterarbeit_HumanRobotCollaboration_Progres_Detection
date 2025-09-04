__author__ = 'mkv-aql'
import socket
import json
import time

HOST = 'localhost'
PORT = 9999
RECONNECT_DELAY = 3  # seconds

def connect_to_server():
    """Try to connect to the server with retries."""
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((HOST, PORT))
            print(f"[Client] Connected to server at {HOST}:{PORT}")
            return s
        except (ConnectionRefusedError, socket.timeout):
            print(f"[Client] Server not available. Retrying in {RECONNECT_DELAY} seconds...")
            time.sleep(RECONNECT_DELAY)

def run_client():
    while True:
        sock = connect_to_server()
        buffer = ""
        try:
            while True:
                data = sock.recv(1024).decode('utf-8')
                if not data:
                    print("[Client] Connection closed by server.")
                    break
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    try:
                        item = json.loads(line)
                        print(f"[Client] Received: {item}")
                    except json.JSONDecodeError as e:
                        print(f"[Client] Failed to parse: {line} — {e}")
        except (ConnectionResetError, BrokenPipeError) as e:
            print(f"[Client] Lost connection to server: {e}")
        finally:
            sock.close()
            print("[Client] Reconnecting...")

if __name__ == "__main__":
    run_client()

