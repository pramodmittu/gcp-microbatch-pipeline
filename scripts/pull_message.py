from google.cloud import pubsub_v1

# Initialize the Subscriber client
project_id = "organic-gecko-440500-d5"
subscription_name = "data_pipeline_topic-sub"
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(project_id, subscription_name)

# Pull messages from the subscription
response = subscriber.pull(
    request={
        "subscription": subscription_path,
        "max_messages": 1,  # Adjust to the number of messages you want to pull at a time
    }
)

# Process the messages
for msg in response.received_messages:
    print(f"Received message: {msg.message.data.decode('utf-8')}")
    # Acknowledge the message
    subscriber.acknowledge(subscription=subscription_path, ack_ids=[msg.ack_id])

