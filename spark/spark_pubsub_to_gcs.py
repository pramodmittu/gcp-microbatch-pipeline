from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp
from pyspark.sql.types import StructType, StructField, StringType
from google.cloud import pubsub_v1
import json, time, argparse

def pull_messages(project_id, subscription_name, max_messages=100):
    subscriber = pubsub_v1.SubscriberClient()
    sub_path = f"projects/{project_id}/subscriptions/{subscription_name}"
    response = subscriber.pull(
        request={"subscription": sub_path, "max_messages": max_messages}
    )
    records = []
    ack_ids = []
    for msg in response.received_messages:
        try:
            data = json.loads(msg.message.data.decode("utf-8"))
            records.append(data)
            ack_ids.append(msg.ack_id)
        except Exception as e:
            print(f"Skipping bad message: {e}")
    if ack_ids:
        subscriber.acknowledge(request={"subscription": sub_path, "ack_ids": ack_ids})
    return records

def main(project_id, subscription_name, output_path, checkpoint_path):
    spark = SparkSession.builder.appName("PubSubToGCS").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    schema = StructType([
        StructField("event_id", StringType(), True),
        StructField("user_id",  StringType(), True),
        StructField("action",   StringType(), True),
        StructField("ts",       StringType(), True),
    ])

    print("Starting microbatch loop — pulling every 30 seconds...")
    batch_num = 0
    while True:
        records = pull_messages(project_id, subscription_name, max_messages=500)
        if records:
            df = spark.createDataFrame(records, schema=schema)
            df = df.withColumn("ingestion_time", current_timestamp())
            out = f"{output_path}/batch_{batch_num:05d}"
            df.write.mode("overwrite").parquet(out)
            print(f"Batch {batch_num}: wrote {df.count()} records to {out}")
            batch_num += 1
        else:
            print(f"No messages yet, sleeping 30s...")
        time.sleep(30)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project_id",      required=True)
    parser.add_argument("--subscription",    required=True)
    parser.add_argument("--output_path",     required=True)
    parser.add_argument("--checkpoint_path", required=True)
    args = parser.parse_args()
    main(args.project_id, args.subscription, args.output_path, args.checkpoint_path)
EOF
