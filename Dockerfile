# syntax=docker/dockerfile:1
# Production Dockerfile for StockEase Inventory Management System
# Lab Experiment 9: Containerized Deployment

FROM python:3.13-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy project code
COPY . /app/

# Collect static assets via WhiteNoise
RUN python manage.py collectstatic --noinput

# Expose server port
EXPOSE 8000

# Run production WSGI via Gunicorn
CMD ["gunicorn", "stockease.wsgi:application", "--config", "gunicorn.conf.py"]
