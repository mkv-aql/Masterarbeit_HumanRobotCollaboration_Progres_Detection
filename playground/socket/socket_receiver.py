__author__ = 'mkv-aql'
# CLIENT, runs second

import socket  # Again, import socket for network communication

# Create a TCP/IP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Connect to the server at localhost:12345
client_socket.connect(('localhost', 12345))

# Infinite loop to receive messages from the server
while True:
    data = client_socket.recv(1024)  # Receive up to 1024 bytes of data
    if data:                         # Check if data is not empty
        print("Received:", data.decode())  # Decode bytes back to string and print
