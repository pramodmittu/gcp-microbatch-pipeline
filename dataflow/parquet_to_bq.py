import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
from apache_beam.io.gcp.bigquery import WriteToBigQuery, BigQueryDisposition
import pyarrow.parquet as pq
import argparse, json, logging
from apache_beam.io import ReadFromParquet

def run(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--input',        required=True)
    parser.add_argument('--output_table', required=True)
    parser.add_argument('--temp_location',required=True)
    known_args, pipeline_args = parser.parse_known_args(argv)

    options = PipelineOptions(pipeline_args)

    with beam.Pipeline(options=options) as p:
        (
            p
            | 'ReadParquet' >> ReadFromParquet(known_args.input)
            | 'WriteToBQ'   >> WriteToBigQuery(
                known_args.output_table,
                write_disposition=BigQueryDisposition.WRITE_APPEND,
                create_disposition=BigQueryDisposition.CREATE_NEVER,
                custom_gcs_temp_location=known_args.temp_location
            )
        )

if __name__ == '__main__':
    logging.getLogger().setLevel(logging.INFO)
    run()
