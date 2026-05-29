#!/bin/bash
set -e

echo "=== AI Multi-Agent OS Setup ==="

echo "Creating Python virtual environment..."
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements/dev.txt
cd ..

echo "Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo "Setting up environment..."
cp .env.example .env || true

echo "Starting Docker services..."
docker compose up -d postgres redis

echo "Running database migrations..."
cd backend
alembic upgrade head
cd ..

echo "Setup complete! Run 'make dev' to start development."
