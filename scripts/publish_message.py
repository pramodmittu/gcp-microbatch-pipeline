from google.cloud import pubsub_v1

# Initialize the Publisher client
project_id = "organic-gecko-440500-d5"
topic_name = "data_pipeline_topic"
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_name)

# Define your message data
message_data = "Hello, BigQuery! This is a test message from Pub/Sub."
message_data = message_data.encode("utf-8")  # Convert message to bytes

# Publish the message
future = publisher.publish(topic_path, data=message_data)
print(f"Published message ID: {future.result()}")

