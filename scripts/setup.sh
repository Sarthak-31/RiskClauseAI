#!/bin/bash

echo "=========================================="
echo "AI Contract Risk Review Agent - Setup"
echo "=========================================="
echo ""

if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your OPENAI_API_KEY"
    echo ""
else
    echo "✓ .env file already exists"
fi

echo "Creating required directories..."
mkdir -p data/raw
mkdir -p data/processed
mkdir -p reports
echo "✓ Directories created"
echo ""

echo "Starting Docker services..."
docker-compose -f docker/docker-compose.yml up -d
echo "✓ Docker services started"
echo ""

echo "Waiting for services to be ready..."
sleep 10
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your OPENAI_API_KEY"
echo "2. Download CUAD dataset from https://huggingface.co/datasets/cuad"
echo "3. Run: python ingestion/ingest_cuad.py --json-path path/to/CUADv1.json"
echo "4. Test: python scripts/test_system.py"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "Qdrant Dashboard: http://localhost:6333/dashboard"
echo ""
