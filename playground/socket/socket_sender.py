__author__ = 'mkv-aql'
# SERVER, runs first
import socket          # Imports Python’s built-in socket library for network communication
import time            # Imports time to use sleep and timestamps

# Create a TCP/IP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Bind the socket to a local address and port
server_socket.bind(('localhost', 12345))
# 'localhost' means it's only accessible on this machine
# 12345 is the port number you’re listening on

# Start listening for incoming connection requests
server_socket.listen(1)
# Only 1 client can connect at a time

print("Waiting for connection...")

# Accept a connection (blocks until a client connects)
conn, addr = server_socket.accept()
print("Connected to:", addr)

# Infinite loop to send data repeatedly
while True:
    data = "Some data at time {}".format(time.time())  # Create a timestamped message
    conn.sendall(data.encode())                        # Convert the string to bytes and send
    time.sleep(1)                                      # Wait for 1 second before sending again

