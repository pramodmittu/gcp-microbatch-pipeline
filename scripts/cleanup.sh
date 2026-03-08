# Create cleanup.sh
cat > ~/gcp-microbatch-pipeline/scripts/cleanup.sh << 'EOF'
#!/bin/bash
# GCP Microbatch Pipeline - Cleanup Script
# WARNING: This deletes ALL pipeline resources!

export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"
export BUCKET_NAME="microbatch-gcs-${PROJECT_ID}"
export TOPIC_NAME="microbatch-topic"
export SUBSCRIPTION_NAME="microbatch-sub"
export DATAPROC_CLUSTER="microbatch-spark-cluster"
export BQ_DATASET="microbatch_dataset"

echo "Deleting Dataproc cluster..."
gcloud dataproc clusters delete $DATAPROC_CLUSTER --region=$REGION --quiet

echo "Deleting Pub/Sub..."
gcloud pubsub subscriptions delete $SUBSCRIPTION_NAME
gcloud pubsub topics delete $TOPIC_NAME

echo "Deleting BigQuery dataset..."
bq rm -r -f $PROJECT_ID:$BQ_DATASET

echo "Deleting GCS bucket..."
gsutil rm -r gs://$BUCKET_NAME

echo "Deleting Cloud Scheduler..."
gcloud scheduler jobs delete dataflow-microbatch-trigger --location=$REGION --quiet

echo "✅ Cleanup complete! No more charges."
EOF
chmod +x ~/gcp-microbatch-pipeline/scripts/cleanup.sh
