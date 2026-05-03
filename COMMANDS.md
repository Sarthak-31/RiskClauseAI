# Quick Command Reference

## Setup Commands

### Initial Setup
```bash
# Windows PowerShell
.\scripts\setup.ps1

# Linux/Mac
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Manual Setup
```bash
# Copy environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-...

# Create directories
mkdir -p data/raw data/processed reports
```

## Docker Commands

### Start Services
```bash
# Start all services
docker-compose -f docker/docker-compose.yml up -d

# Start specific service
docker-compose -f docker/docker-compose.yml up -d api
```

### Stop Services
```bash
# Stop all services
docker-compose -f docker/docker-compose.yml down

# Stop and remove volumes (WARNING: deletes data)
docker-compose -f docker/docker-compose.yml down -v
```

### View Logs
```bash
# All services
docker-compose -f docker/docker-compose.yml logs -f

# Specific service
docker-compose -f docker/docker-compose.yml logs -f api
docker-compose -f docker/docker-compose.yml logs -f qdrant
docker-compose -f docker/docker-compose.yml logs -f postgres
docker-compose -f docker/docker-compose.yml logs -f redis
```

### Restart Services
```bash
# Restart all
docker-compose -f docker/docker-compose.yml restart

# Restart specific service
docker-compose -f docker/docker-compose.yml restart api
```

### Check Status
```bash
# List running containers
docker-compose -f docker/docker-compose.yml ps

# Check container health
docker ps
```

### Rebuild Services
```bash
# Rebuild API container
docker-compose -f docker/docker-compose.yml build api

# Rebuild and restart
docker-compose -f docker/docker-compose.yml up -d --build
```

## Data Ingestion Commands

### Ingest CUAD Dataset
```bash
# Install dependencies first
pip install -r requirements.txt

# Test with 10 contracts
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json \
  --max-contracts 10

# Full ingestion (510 contracts)
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json

# Custom batch size
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json \
  --batch-size 50
```

## Testing Commands

### Automated Tests
```bash
# Run full test suite
python scripts/test_system.py

# Run with verbose output
python -v scripts/test_system.py
```

### Manual API Tests
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Review contract
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d @examples/sample_contract.json

# Query clauses
curl -X POST http://localhost:8000/api/v1/query-clauses \
  -H "Content-Type: application/json" \
  -d '{
    "query": "termination clauses",
    "clause_type": "Termination",
    "top_k": 5
  }'

# Get pending approvals
curl http://localhost:8000/api/v1/approvals/pending

# Get specific approval
curl http://localhost:8000/api/v1/approvals/{request_id}

# Update approval
curl -X PUT http://localhost:8000/api/v1/approvals/{request_id} \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved",
    "approved_by": "John Doe",
    "notes": "Approved"
  }'
```

## Database Commands

### PostgreSQL
```bash
# Connect to database
docker exec -it contract-agent-postgres psql -U contract_user -d contract_db

# Inside psql:
# List tables
\dt

# Query approvals
SELECT * FROM approval_requests ORDER BY created_at DESC LIMIT 10;

# Query review history
SELECT * FROM review_history ORDER BY created_at DESC LIMIT 10;

# Exit
\q
```

### Redis
```bash
# Connect to Redis
docker exec -it contract-agent-redis redis-cli

# Inside redis-cli:
# List all keys
KEYS *

# Get specific key
GET contract_review:*

# Check TTL
TTL contract_review:*

# Clear all cache
FLUSHDB

# Exit
exit
```

### Qdrant
```bash
# Check collections
curl http://localhost:6333/collections

# Get collection info
curl http://localhost:6333/collections/contract_clauses

# Count points
curl http://localhost:6333/collections/contract_clauses/points/count

# Access dashboard
# http://localhost:6333/dashboard
```

## Development Commands

### Install Dependencies
```bash
# Install all dependencies
pip install -r requirements.txt

# Install specific package
pip install package-name

# Update requirements
pip freeze > requirements.txt
```

### Run API Locally (without Docker)
```bash
# Set environment variables
export OPENAI_API_KEY=your_key
export QDRANT_HOST=localhost
export POSTGRES_HOST=localhost
export REDIS_HOST=localhost

# Run API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Python Interactive Testing
```bash
# Start Python shell
python

# Import and test components
>>> from app.agents.clause_detector import ClauseDetectionAgent
>>> from app.config import settings
>>> agent = ClauseDetectionAgent(settings.OPENAI_API_KEY)
>>> result = agent.detect_clauses("Sample contract text...")
>>> print(result)
```

## Monitoring Commands

### View API Logs
```bash
# Real-time logs
docker-compose -f docker/docker-compose.yml logs -f api

# Last 100 lines
docker-compose -f docker/docker-compose.yml logs --tail=100 api

# Logs since timestamp
docker-compose -f docker/docker-compose.yml logs --since 2024-04-28T10:00:00 api
```

### Check Resource Usage
```bash
# Docker stats
docker stats

# Specific container
docker stats contract-agent-api
```

### Check Disk Usage
```bash
# Docker volumes
docker volume ls

# Volume size
docker system df -v
```

## Cleanup Commands

### Clear Cache
```bash
# Redis cache
docker exec -it contract-agent-redis redis-cli FLUSHDB

# Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Clear Reports
```bash
# Remove all generated reports
rm -rf reports/*.pdf

# Windows
del reports\*.pdf
```

### Clear Data
```bash
# Remove processed data
rm -rf data/processed/*

# Remove raw data (be careful!)
rm -rf data/raw/*
```

### Full Reset
```bash
# Stop and remove everything
docker-compose -f docker/docker-compose.yml down -v

# Remove generated files
rm -rf reports/*.pdf
rm -rf data/processed/*

# Restart fresh
docker-compose -f docker/docker-compose.yml up -d
```

## Troubleshooting Commands

### Check Service Health
```bash
# API health
curl http://localhost:8000/api/v1/health

# Qdrant health
curl http://localhost:6333/

# PostgreSQL connection
docker exec -it contract-agent-postgres pg_isready -U contract_user

# Redis connection
docker exec -it contract-agent-redis redis-cli ping
```

### View Service Ports
```bash
# List all ports
docker-compose -f docker/docker-compose.yml ps

# Check if port is in use
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000
```

### Restart Specific Service
```bash
# Restart API
docker-compose -f docker/docker-compose.yml restart api

# Restart database
docker-compose -f docker/docker-compose.yml restart postgres
```

### View Container Details
```bash
# Inspect container
docker inspect contract-agent-api

# Enter container shell
docker exec -it contract-agent-api /bin/bash

# View container logs
docker logs contract-agent-api
```

## Backup Commands

### Backup PostgreSQL
```bash
# Backup database
docker exec -t contract-agent-postgres pg_dump -U contract_user contract_db > backup.sql

# Restore database
docker exec -i contract-agent-postgres psql -U contract_user contract_db < backup.sql
```

### Backup Qdrant
```bash
# Create snapshot
curl -X POST http://localhost:6333/collections/contract_clauses/snapshots

# Download snapshot
curl http://localhost:6333/collections/contract_clauses/snapshots/{snapshot_name} \
  --output qdrant_backup.snapshot
```

### Backup Reports
```bash
# Create archive
tar -czf reports_backup.tar.gz reports/

# Windows
Compress-Archive -Path reports\* -DestinationPath reports_backup.zip
```

## Performance Commands

### Load Testing
```bash
# Install Apache Bench
# Ubuntu: sudo apt-get install apache2-utils
# Mac: brew install httpd

# Test health endpoint
ab -n 100 -c 10 http://localhost:8000/api/v1/health

# Test review endpoint (with POST data)
ab -n 10 -c 2 -p examples/sample_contract.json \
  -T application/json \
  http://localhost:8000/api/v1/review
```

### Memory Usage
```bash
# Check container memory
docker stats --no-stream

# Check Python memory
docker exec -it contract-agent-api python -c "
import psutil
print(f'Memory: {psutil.virtual_memory().percent}%')
"
```

## Documentation Commands

### View API Docs
```bash
# Open in browser
# http://localhost:8000/docs (Swagger UI)
# http://localhost:8000/redoc (ReDoc)

# Generate OpenAPI spec
curl http://localhost:8000/openapi.json > openapi.json
```

### Generate Documentation
```bash
# Install pdoc
pip install pdoc

# Generate HTML docs
pdoc --html --output-dir docs app/
```

## Git Commands (if using version control)

### Initial Commit
```bash
git init
git add .
git commit -m "Initial commit: AI Contract Risk Review Agent"
```

### Ignore Files
```bash
# .gitignore already includes:
# - .env
# - __pycache__/
# - data/
# - reports/
# - Docker volumes
```

## Quick Reference

### Most Common Commands
```bash
# Start system
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose -f docker/docker-compose.yml logs -f api

# Test system
python scripts/test_system.py

# Stop system
docker-compose -f docker/docker-compose.yml down

# Access API docs
# http://localhost:8000/docs
```

### Emergency Commands
```bash
# Full restart
docker-compose -f docker/docker-compose.yml restart

# Force rebuild
docker-compose -f docker/docker-compose.yml up -d --build --force-recreate

# Clear everything and start fresh
docker-compose -f docker/docker-compose.yml down -v
docker-compose -f docker/docker-compose.yml up -d
```

---

**Quick Command Reference Version**: 1.0.0  
**Last Updated**: 2024-04-28
