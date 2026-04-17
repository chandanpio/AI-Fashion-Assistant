import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import argparse
from loguru import logger

from ingestion.pipeline import IngestionPipeline

## This script is being prepared to test the functionality of the IngestionPipeline.
## It will ingest documents from a specified directory,
## processes them, and stores them in a vector store.

def main():
    parser = argparse.ArgumentParser(
        description="Ingest documents into vector store"
    )
    parser.parse_args()

    logger.info("Starting ingestion pipeline")

    pipeline = IngestionPipeline()
    pipeline.run()

    logger.success("Ingestion completed successfully")


if __name__ == "__main__":
    main()
