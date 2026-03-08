# Create README.md
cat > ~/gcp-microbatch-pipeline/README.md << 'EOF'
# GCP Microbatch Pipeline 🚀

A production-ready microbatch data pipeline on Google Cloud Platform that ingests real-time events, processes them with Apache Spark, and loads them into BigQuery every 15 minutes.

## Architecture
```
Producer
   │
   ▼
Pub/Sub Topic (microbatch-topic)
   │
   ▼
Pub/Sub Subscription (microbatch-sub)
   │
   ▼
Dataproc Cluster ──► Apache Spark Job (continuous, polls every 30s)
   │
   ▼
GCS Bucket (raw-data/*.parquet)
   │
   ▼
Cloud Scheduler (every 15 mins) ──► Dataflow Job
   │
   ▼
BigQuery Table (microbatch_dataset.events)
```

## Pipeline Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Message Bus | GCP Pub/Sub | Ingests real-time events |
| Stream Processor | Apache Spark on Dataproc | Reads messages, writes Parquet |
| Storage | GCS | Intermediate Parquet storage |
| Batch Loader | GCP Dataflow + Apache Beam | Loads Parquet → BigQuery |
| Scheduler | Cloud Scheduler | Triggers Dataflow every 15 mins |
| Data Warehouse | BigQuery | Final analytics destination |

## Repo Structure
```
gcp-microbatch-pipeline/
├── spark/
│   └── spark_pubsub_to_gcs.py     # Spark streaming job
├── dataflow/
│   └── parquet_to_bq.py           # Apache Beam pipeline
├── scripts/
│   ├── setup.sh                   # One-click setup
│   ├── cleanup.sh                 # One-click cleanup
│   ├── publish_message.py         # Test message publisher
│   └── pull_message.py            # Test message puller
├── requirements.txt
├── setup.py
└── README.md
```

## Prerequisites

- GCP Project with billing enabled
- `gcloud` CLI installed and authenticated
- Python 3.8+ with virtualenv
- Apache Beam: `pip install 'apache-beam[gcp]' pyarrow`

## Quick Start
```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/gcp-microbatch-pipeline.git
cd gcp-microbatch-pipeline

# 2. Configure your project
vi scripts/setup.sh   # update PROJECT_ID and variables

# 3. Run setup
chmod +x scripts/setup.sh
./scripts/setup.sh

# 4. Submit Spark job
gcloud dataproc jobs submit pyspark \
  gs://YOUR_BUCKET/spark-scripts/spark_pubsub_to_gcs.py \
  --cluster=microbatch-spark-cluster \
  --region=us-central1 \
  -- \
  --project_id=YOUR_PROJECT_ID \
  --subscription=microbatch-sub \
  --output_path=gs://YOUR_BUCKET/raw-data \
  --checkpoint_path=gs://YOUR_BUCKET/checkpoints/spark

# 5. Run Dataflow manually (or let Scheduler trigger it)
python3 dataflow/parquet_to_bq.py \
  --input="gs://YOUR_BUCKET/raw-data/**/*.parquet" \
  --output_table="PROJECT:DATASET.TABLE" \
  --temp_location="gs://YOUR_BUCKET/dataflow-temp/" \
  --runner=DataflowRunner \
  --project=YOUR_PROJECT_ID \
  --region=us-central1 \
  --staging_location="gs://YOUR_BUCKET/dataflow-staging/" \
  --requirements_file=requirements.txt
```

## Cleanup
```bash
./scripts/cleanup.sh
```

## Key Learnings

- Spark Structured Streaming Pub/Sub connector JARs are unreliable — using `google-cloud-pubsub` Python client directly is more stable on Dataproc
- Dataflow Flex Templates for Parquet→BQ don't exist as pre-built — Apache Beam `ReadFromParquet` is the right approach
- Always use `--project_id` not `--project` with the `bq` CLI
- Virtual environments are essential when running Beam locally on Mac (Homebrew Python conflicts)

## Author

**Pramod** — Data Engineer
[LinkedIn](https://linkedin.com/in/YOUR_PROFILE) | [Medium](https://medium.com/@YOUR_PROFILE)
EOF
