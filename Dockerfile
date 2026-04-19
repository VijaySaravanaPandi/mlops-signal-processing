FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and default files
COPY run.py .
COPY config.yaml .
COPY data/data.csv .

# Create output directory for convenience (though run.py handles it)
RUN mkdir -p /app/output

# Default command to run the batch job
ENTRYPOINT ["python", "run.py"]
CMD ["--input", "data.csv", "--config", "config.yaml", "--output", "metrics.json", "--log-file", "run.log"]