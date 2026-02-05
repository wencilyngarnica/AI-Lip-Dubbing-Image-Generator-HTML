# Multi-stage build for SadTalker Lip Dubbing application

# Stage 1: Base image with Python and dependencies
FROM python:3.10-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    ffmpeg \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Application image
FROM base

WORKDIR /app

# Copy application files
COPY app.py .
COPY sadtalker_predictor.py .
COPY run_server.py .
COPY config.ini .
COPY index.html .
COPY sadtalker_api_client.js .

# Create directories
RUN mkdir -p uploads outputs checkpoints

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Start the server
CMD ["python", "run_server.py", "--host", "0.0.0.0", "--port", "5000"]
