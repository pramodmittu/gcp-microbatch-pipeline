# Create setup.sh
cat > ~/gcp-microbatch-pipeline/scripts/setup.sh << 'EOF'
#!/bin/bash
# GCP Microbatch Pipeline - Full Setup Script
# Run this to recreate the entire pipeline from scratch

# ─── CONFIGURE THESE ───────────────────────────────────────
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"
export ZONE="us-central1-a"
export BUCKET_NAME="microbatch-gcs-${PROJECT_ID}"
export TOPIC_NAME="microbatch-topic"
export SUBSCRIPTION_NAME="microbatch-sub"
export DATAPROC_CLUSTER="microbatch-spark-cluster"
export BQ_DATASET="microbatch_dataset"
export BQ_TABLE="events"
# ───────────────────────────────────────────────────────────

echo "Step 1: Enabling APIs..."
gcloud services enable pubsub.googleapis.com dataproc.googleapis.com \
  dataflow.googleapis.com bigquery.googleapis.com storage.googleapis.com \
  cloudscheduler.googleapis.com

echo "Step 2: Creating GCS bucket..."
gsutil mb -p $PROJECT_ID -c STANDARD -l $REGION gs://$BUCKET_NAME
gsutil mkdir gs://$BUCKET_NAME/raw-data/
gsutil mkdir gs://$BUCKET_NAME/spark-scripts/
gsutil mkdir gs://$BUCKET_NAME/dataflow-temp/
gsutil mkdir gs://$BUCKET_NAME/dataflow-staging/

echo "Step 3: Creating Pub/Sub topic and subscription..."
gcloud pubsub topics create $TOPIC_NAME --project=$PROJECT_ID
gcloud pubsub subscriptions create $SUBSCRIPTION_NAME \
  --topic=$TOPIC_NAME \
  --ack-deadline=60 \
  --message-retention-duration=7d \
  --project=$PROJECT_ID

echo "Step 4: Creating Dataproc cluster..."
gcloud dataproc clusters create $DATAPROC_CLUSTER \
  --region=$REGION \
  --zone=$ZONE \
  --master-machine-type=n1-standard-4 \
  --worker-machine-type=n1-standard-4 \
  --num-workers=2 \
  --image-version=2.1-debian11 \
  --project=$PROJECT_ID

echo "Step 5: Uploading Spark script..."
gsutil cp spark/spark_pubsub_to_gcs.py gs://$BUCKET_NAME/spark-scripts/

echo "Step 6: Creating BigQuery dataset and table..."
bq mk --dataset --location=$REGION --project_id=$PROJECT_ID $BQ_DATASET
bq mk --table --project_id=$PROJECT_ID \
  ${BQ_DATASET}.${BQ_TABLE} \
  message_id:STRING,ingestion_time:TIMESTAMP,event_id:STRING,user_id:STRING,action:STRING,ts:STRING

echo "✅ Setup complete!"
EOF
chmod +x ~/gcp-microbatch-pipeline/scripts/setup.sh
