# MLOps Batch Job - Technical Assessment

This project implements a minimal MLOps-style batch job in Python that demonstrates reproducibility, observability, and deployment readiness.

## Features
- **Reproducibility**: Deterministic runs via `config.yaml` and random seed.
- **Observability**: Structured logging to `run.log` and machine-readable metrics to `metrics.json`.
- **Deployment Readiness**: Full Docker support with a one-command run.

## Local Setup

### Prerequisites
- Python 3.9+
- pip

### Installation
```bash
pip install -r requirements.txt
```

### Running Locally
Run the batch job using the following command:
```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker Instructions

### Build the Image
```bash
docker build -t mlops-task .
```

### Run the Container
```bash
docker run --rm mlops-task
```

## Sample Output (metrics.json)
```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4989,
  "latency_ms": 56,
  "seed": 42,
  "status": "success"
}
```
