#!/usr/bin/env python3
import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

def setup_logger(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument("--input", required=True, help="Input CSV file")
    parser.add_argument("--config", required=True, help="YAML config file")
    parser.add_argument("--output", required=True, help="Output metrics JSON")
    parser.add_argument("--log-file", required=True, help="Log file path")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    logger.info("Job start timestamp: %s", datetime.now().isoformat())

    start_time = time.time()
    version = "unknown"
    seed = None

    try:
        # 1) Load + validate config
        logger.info("Loading config from %s", args.config)
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
        
        if not all(k in config for k in ('seed', 'window', 'version')):
            raise ValueError("Missing required fields in config (seed, window, version)")
        
        seed = config['seed']
        window = config['window']
        version = config['version']
        
        np.random.seed(seed)
        logger.info("Config loaded + validated (seed=%d, window=%d, version=%s)", seed, window, version)

        # 2) Load + validate dataset
        logger.info("Loading dataset from %s", args.input)
        if not Path(args.input).exists():
            raise FileNotFoundError(f"Input file not found: {args.input}")
            
        df = pd.read_csv(args.input)
        if df.empty:
            raise ValueError("Empty file")
        if 'close' not in df.columns:
            raise ValueError("Missing required column (close)")
        
        rows_loaded = len(df)
        logger.info("Rows loaded: %d", rows_loaded)

        # 3) Rolling mean
        logger.info("Processing steps: rolling mean")
        df['rolling_mean'] = df['close'].rolling(window=window).mean()
        
        # 4) Signal
        logger.info("Processing steps: signal generation")
        # Handle first window-1 rows: signal = 0 since rolling_mean is NaN
        df['signal'] = 0
        mask = df['rolling_mean'].notna()
        df.loc[mask, 'signal'] = (df.loc[mask, 'close'] > df.loc[mask, 'rolling_mean']).astype(int)

        # 5) Metrics + timing
        latency_ms = int((time.time() - start_time) * 1000)
        signal_rate = float(df['signal'].mean())
        
        metrics = {
            "version": version,
            "rows_processed": rows_loaded,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        logger.info("Metrics summary: %s", json.dumps(metrics))
        
        with open(args.output, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        # Print final metrics JSON to stdout for Docker requirements
        print(json.dumps(metrics, indent=2))
        
        logger.info("Job end + status: success")
        sys.exit(0)

    except Exception as e:
        logger.error("Error occurred: %s", str(e))
        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        with open(args.output, 'w') as f:
            json.dump(error_metrics, f, indent=2)
        
        # Also print error to stdout
        print(json.dumps(error_metrics, indent=2))
        
        logger.info("Job end + status: failed")
        sys.exit(1)

if __name__ == "__main__":
    main()