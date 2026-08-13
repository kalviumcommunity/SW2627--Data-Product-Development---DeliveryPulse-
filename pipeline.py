import os
import pandas as pd
import logging
import argparse
from datetime import datetime

# Configure logging to write to both stdout and a log file
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

def ingest(file_path):
    """Stage 1: Load raw data from CSV."""
    logger.info(f"Ingesting data from: {file_path}")
    if not os.path.exists(file_path):
        logger.error(f"Input file path does not exist: {file_path}")
        raise FileNotFoundError(f"File {file_path} missing.")
        
    df = pd.read_csv(file_path)
    logger.info(f"Successfully ingested {len(df)} rows.")
    return df

def clean(df):
    """Stage 2: Clean and validate dataset."""
    logger.info("Starting cleaning phase...")
    initial_rows = len(df)
    
    # 1. Drop records missing critical identifier keys
    df = df.dropna(subset=["customer_id", "amount"])
    logger.info(f"Dropped missing values: {initial_rows - len(df)} rows removed.")
    
    # 2. Enforce numeric typing
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    
    # 3. Filter out non-positive order values
    pre_filter = len(df)
    df = df[df["amount"] > 0]
    logger.info(f"Filtered non-positive amounts: {pre_filter - len(df)} rows removed.")
    
    logger.info(f"Cleaning complete. Retained {len(df)} of {initial_rows} rows.")
    return df

def aggregate(df):
    """Stage 3: Compute business metrics aggregations."""
    logger.info("Starting aggregation phase...")
    
    # Calculate revenue and counts by segment
    agg = df.groupby("segment").agg(
        revenue=("amount", "sum"),
        orders=("order_id", "count")
    ).reset_index()
    
    logger.info(f"Aggregation complete. Compiled metrics for {len(agg)} segments:")
    for idx, row in agg.iterrows():
        logger.info(f" - Segment: {row['segment']} | Revenue: ${row['revenue']:,.2f} | Orders: {row['orders']}")
        
    return agg

def output(df, agg, output_dir):
    """Stage 4: Export processed data files."""
    logger.info(f"Writing output CSVs to target directory: {output_dir}")
    os.makedirs(output_dir, exist_ok=True)
    
    cleaned_path = os.path.join(output_dir, "cleaned.csv")
    aggregated_path = os.path.join(output_dir, "aggregated.csv")
    
    df.to_csv(cleaned_path, index=False)
    logger.info(f"✓ Cleaned data exported: {cleaned_path}")
    
    agg.to_csv(aggregated_path, index=False)
    logger.info(f"✓ Aggregated data exported: {aggregated_path}")
    
    logger.info("Pipeline execution complete. All stages finished successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Ingest-Clean-Aggregate-Output Pipeline")
    parser.add_argument("--input", required=True, help="Path to raw input CSV file")
    parser.add_argument("--output", default="output", help="Output directory for processed CSV files")
    args = parser.parse_args()
    
    raw = ingest(args.input)
    cleaned = clean(raw)
    aggregated = aggregate(cleaned)
    output(cleaned, aggregated, args.output)
