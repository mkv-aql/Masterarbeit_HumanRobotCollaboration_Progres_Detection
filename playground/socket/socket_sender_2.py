__author__ = 'mkv-aql'
# SERVER, runs second

HOST = 'localhost'
PORT = 12345

import socket  # Import socket module to handle network connections
import time  # Import time to get timestamps and sleep between sends

# Create a TCP/IP socket (AF_INET = IPv4, SOCK_STREAM = TCP)
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Connect to the server running on localhost at port 12345
# Try to connect repeatedly until successful
while True:
    try:
        client_socket.connect((HOST, PORT))
        print(f"Connected to server at {HOST}:{PORT}")
        break  # Exit the loop once connected
    except (ConnectionRefusedError, OSError):
        print("Server not available. Retrying in 3 seconds...")
        time.sleep(3)

try:
    while True:
        # Create a message with the current timestamp
        message = f"Timestamp: {time.time()}"

        # Send the message as bytes
        client_socket.sendall(message.encode())
        print("Sent:", message)

        # Wait for a reply from the server
        response = client_socket.recv(1024).decode()  # 1024 = max number of bytes to receive
        print("Received from server:", response)

        # Wait 1 second before sending next message
        time.sleep(1)

except KeyboardInterrupt:
    # Graceful shutdown on Ctrl+C
    print("\nClosing connection.")
    client_socket.close()

