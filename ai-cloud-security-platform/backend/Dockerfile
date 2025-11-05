# Backend Dockerfile for AI Cloud Security Platform
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs data/user_models data/model_registry data/training_data

# Expose port
EXPOSE 8001

# Run the application
CMD ["python", "-m", "app.main"]
