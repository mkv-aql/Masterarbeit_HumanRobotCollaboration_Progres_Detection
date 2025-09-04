__author__ = 'mkv-aql'
# SERVER
import redis       # Imports the Redis client library
import time        # For timestamps and sleeping

# Create a connection to the local Redis server
r = redis.Redis(host='localhost', port=6379, db=0)
# host: Redis server address
# port: default Redis port
# db: Redis supports multiple databases; 0 is the default

channel = 'assembly_data_channel'  # Define the channel name to publish messages to

print("Publisher started...")

# Loop to continuously publish data
while True:
    message = f"Current timestamp: {time.time()}"  # Generate message with timestamp
    r.publish(channel, message)                    # Publish message to the channel
    print("Sent:", message)                        # Log to terminal
    time.sleep(1)                                   # Wait 1 second
