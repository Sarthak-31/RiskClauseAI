# Quick Start Guide

Get the AI Contract Risk Review Agent running in 5 minutes!

## Prerequisites

- Docker Desktop installed and running
- OpenAI API key
- Python 3.11+ (optional, for local testing)

## Step 1: Setup Environment

### Windows (PowerShell)
```powershell
cd contract-agent
.\scripts\setup.ps1
```

### Linux/Mac
```bash
cd contract-agent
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

# Start services
docker-compose -f docker/docker-compose.yml up -d
```

## Step 2: Verify Services

Check that all services are running:

```bash
docker-compose -f docker/docker-compose.yml ps
```

You should see:
- ✅ contract-agent-api (port 8000)
- ✅ contract-agent-qdrant (port 6333)
- ✅ contract-agent-postgres (port 5432)
- ✅ contract-agent-redis (port 6379)

## Step 3: Access API Documentation

Open your browser:
```
http://localhost:8000/docs
```

You'll see the interactive Swagger UI with all API endpoints.

## Step 4: Test Without Dataset (Quick Demo)

You can test the system immediately without ingesting the full CUAD dataset:

```bash
# Install Python dependencies (if not using Docker)
pip install requests

# Run test script
python scripts/test_system.py
```

This will:
1. Check system health
2. Review a sample vendor agreement
3. Generate risk assessment
4. Create PDF report
5. Show pending approvals

## Step 5: Ingest CUAD Dataset (Optional)

For full functionality with 510 contracts:

### Download CUAD Dataset

**Option 1: Hugging Face**
```bash
# Visit https://huggingface.co/datasets/cuad
# Download CUADv1.json
```

**Option 2: Git Clone**
```bash
git clone https://github.com/TheAtticusProject/cuad.git
```

### Run Ingestion

```bash
# Install dependencies
pip install -r requirements.txt

# Ingest dataset (test with 10 contracts first)
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json \
  --max-contracts 10

# Full ingestion (510 contracts, takes ~30-60 minutes)
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json
```

## Step 6: Use the API

### Example 1: Review a Contract

```bash
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d @examples/sample_contract.json
```

### Example 2: Query Clause Knowledge

```bash
curl -X POST http://localhost:8000/api/v1/query-clauses \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are standard termination clauses?",
    "clause_type": "Termination",
    "top_k": 5
  }'
```

### Example 3: Check Pending Approvals

```bash
curl http://localhost:8000/api/v1/approvals/pending
```

## Step 7: View Generated Reports

Reports are saved in the `reports/` directory:

```bash
ls -la reports/
```

You'll find PDF reports like:
- `contract_review_20240428_123456.pdf`

## Common Commands

### View Logs
```bash
# All services
docker-compose -f docker/docker-compose.yml logs -f

# API only
docker-compose -f docker/docker-compose.yml logs -f api

# Qdrant only
docker-compose -f docker/docker-compose.yml logs -f qdrant
```

### Restart Services
```bash
docker-compose -f docker/docker-compose.yml restart
```

### Stop Services
```bash
docker-compose -f docker/docker-compose.yml down
```

### Stop and Remove Data
```bash
docker-compose -f docker/docker-compose.yml down -v
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, edit `docker/docker-compose.yml`:

```yaml
api:
  ports:
    - "8001:8000"  # Change 8000 to 8001
```

### OpenAI API Errors

Make sure your `.env` file has a valid API key:
```bash
OPENAI_API_KEY=sk-proj-...
```

### Database Connection Errors

Wait 10-15 seconds after starting services for databases to initialize:
```bash
docker-compose -f docker/docker-compose.yml up -d
sleep 15
python scripts/test_system.py
```

### Qdrant Collection Not Found

Initialize the collection by running ingestion:
```bash
python ingestion/ingest_cuad.py \
  --json-path path/to/CUADv1.json \
  --max-contracts 1
```

## Next Steps

1. **Explore API**: Visit http://localhost:8000/docs
2. **Review Sample Output**: Check `reports/` directory
3. **Customize Prompts**: Edit `app/prompts/agent_prompts.py`
4. **Add Custom Clauses**: Modify `ingestion/chunker.py`
5. **Integrate with Tools**: Use the API in your applications

## Resources

- **API Docs**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard
- **CUAD Dataset**: https://huggingface.co/datasets/cuad
- **Full README**: See README.md

## Support

Having issues? Check:
1. Docker is running: `docker ps`
2. Services are healthy: `docker-compose -f docker/docker-compose.yml ps`
3. Logs for errors: `docker-compose -f docker/docker-compose.yml logs`
4. API is accessible: `curl http://localhost:8000/api/v1/health`

---

**You're all set! 🚀**

Start reviewing contracts with AI-powered risk analysis!
