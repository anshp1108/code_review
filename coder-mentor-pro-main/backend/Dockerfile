# Multi-stage Dockerfile: build Vite frontend, then Python runtime

# Stage 1: build frontend
FROM node:18-alpine AS frontend-build
WORKDIR /app

# Copy package files and install dependencies
COPY package.json package-lock.json* ./
RUN npm ci --legacy-peer-deps || npm install

# Copy the full project (frontend source assumed at repo root)
COPY . .

# Build the frontend
RUN npm run build

# Stage 2: Python runtime
FROM python:3.11-slim
WORKDIR /app

# Install system deps required for Python packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy built frontend from previous stage
COPY --from=frontend-build /app/dist ./dist

# Copy backend source
COPY src/ ./src
COPY index.html ./index.html

# Create uploads and reports directories
RUN mkdir -p uploads reports

ENV PORT=8080
EXPOSE 8080

# Run gunicorn, expanding PORT environment variable at runtime
CMD ["sh", "-c", "gunicorn src.app:app --bind 0.0.0.0:${PORT:-8080} --workers 2 --threads 4"]
