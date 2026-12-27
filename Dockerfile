# ============================================================
# OKTIMAS AI AGENT — PRODUCTION CLOUD CONTAINER (v100)
# ============================================================
FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Install system dependencies (curl, git, ffmpeg, tesseract-ocr)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    ffmpeg \
    tesseract-ocr \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir edge-tts beautifulsoup4 requests

# Copy full application
COPY . .

# Expose ports:
# 8765: Backend Agent API
# 8766: Web Dashboard
# 8770: Cloud Mesh Daemon
EXPOSE 8765 8766 8770

# Default entrypoint: Start Cloud Mesh Daemon and Agent Loop
CMD ["python", "-c", "from brain.cloud_mesh_daemon import cloud_daemon; print(cloud_daemon.start()); import time; time.sleep(1e9)"]
