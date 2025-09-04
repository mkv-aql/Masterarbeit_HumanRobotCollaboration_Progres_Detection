__author__ = 'mkv-aql'
import redis  # Import Redis client

# Create a connection to the Redis server
r = redis.Redis(host='localhost', port=6379, db=0)

# Create a Pub/Sub object that listens to channels
pubsub = r.pubsub()

channel = 'assembly_data_channel'  # Same channel name used by the publisher

pubsub.subscribe(channel)  # Subscribe to that channel

print("Subscriber started. Waiting for messages...")

# Listen for messages indefinitely
for message in pubsub.listen():
    if message['type'] == 'message':  # Ignore non-message types (like 'subscribe' events)
        print("Received:", message['data'].decode())  # Print the message content
