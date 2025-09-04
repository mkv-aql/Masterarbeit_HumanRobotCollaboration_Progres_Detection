__author__ = 'mkv-aql'
# CLIENT, runs first
import socket
import sqlite3
import time

import socket           # For networking
import sqlite3          # For SQLite database

# ----- SET UP DATABASE -----

# Connect to or create a SQLite database file
conn_db = sqlite3.connect("../receiver_history.db")

# Create a cursor to run SQL commands
cursor = conn_db.cursor()

# Create a table if it doesn't already exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS logs (
    timestamp REAL,
    message TEXT
)
""")
conn_db.commit()  # Save the changes to the database

# ----- SET UP SERVER -----

# Create a TCP/IP socket (server side)
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Bind the socket to localhost and port 12345
server_socket.bind(('localhost', 12345))

# Listen for incoming connections (1 means it will queue 1 connection max)
server_socket.listen(1)

print("Server listening on port 12345...")

# Wait for a client to connect (this blocks)
conn, addr = server_socket.accept()
print("Connection from:", addr)

try:
    while True:
        # Receive data from the client (1024 bytes max)
        data = conn.recv(1024)

        # If no data is received, client likely disconnected
        if not data:
            break

        # Decode the bytes into a string
        decoded = data.decode()

        # Get the current timestamp
        timestamp = time.time()

        # Insert the received message into the SQLite database
        cursor.execute("INSERT INTO logs (timestamp, message) VALUES (?, ?)", (timestamp, decoded))
        conn_db.commit()  # Save the log to the DB

        print("Logged:", decoded)  # Output to server console

        # Create a reply message (ACK)
        reply = f"ACK for: {decoded}"

        # Send the reply back to the sender
        conn.sendall(reply.encode())

except KeyboardInterrupt:
    # Handle Ctrl+C gracefully
    print("\nShutting down.")
finally:
    # Close the database, connection, and socket cleanly
    conn_db.close()
    conn.close()
    server_socket.close()

