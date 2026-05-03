# RiskClause AI 📜⚖️

> Because nobody actually reads those 47-page vendor agreements

An AI-powered contract analysis system that spots risky clauses, flags legal landmines, and generates safer alternatives—all while you grab coffee.

## Why This Exists

Ever signed a contract without reading it? Yeah, me too. But when you're a legal team reviewing hundreds of vendor agreements, NDAs, and service contracts, that's not really an option. This tool automates the boring (but critical) parts:

- 🔍 **Finds sketchy clauses** - Auto-renewal traps, unlimited liability, one-sided termination rights
- ⚠️ **Rates risk levels** - Not all red flags are created equal
- ✍️ **Suggests fixes** - Here's what a safer version could look like
- 📊 **Generates reports** - PDF summaries for stakeholders who don't care about the details

Built with RAG (Retrieval-Augmented Generation) so it learns from 510 real contracts with expert annotations.

## What's Inside

### The AI Squad (3 Agents)

1. **Clause Detective** - Scans contracts and identifies important clauses (termination, liability, payment terms, etc.)
2. **Risk Analyst** - Evaluates each clause for potential issues and assigns severity scores
3. **Contract Advisor** - Recommends safer alternative wording based on similar clauses

### The Tech Stack

- **Backend**: FastAPI
- **Vector DB**: Qdrant
- **Database**: PostgreSQL
- **Cache**: Redis
- **LLM**: Azure OpenAI GPT-4
- **Embeddings**: Local sentence-transformers

### The Dataset

**CUAD** (Contract Understanding Atticus Dataset):

- 510 commercial contracts
- 13,000+ expert annotations
- 41 clause types (indemnity, IP assignment, termination, etc.)
- Real-world vendor agreements, NDAs, licensing deals

[Download from Hugging Face](https://huggingface.co/datasets/cuad)

## Quick Start

### What You Need

- Docker (for running services)
- Azure OpenAI API key (for GPT-4)
- ~10GB disk space (for the dataset + Docker images)
- Coffee (optional but recommended)

### Setup (5 minutes)

```bash
# 1. Clone this bad boy
git clone https://github.com/yourusername/contract-agent.git
cd contract-agent

# 2. Copy environment template
cp .env.example .env

# 3. Add your Azure OpenAI credentials to .env
# USE_AZURE_OPENAI=true
# AZURE_OPENAI_API_KEY=your-key
# AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
# AZURE_OPENAI_DEPLOYMENT=gpt-4

# 4. Fire up the services
docker compose -f docker/docker-compose.yml up -d

# 5. Wait ~30 seconds for everything to start
# Check status: docker compose -f docker/docker-compose.yml ps
```

### Ingest the Dataset

```bash
# Download CUAD dataset first
# https://huggingface.co/datasets/cuad/resolve/main/CUADv1.json
# Save to: cuad/CUADv1.json

# Install Python dependencies (if running locally)
pip install -r requirements-light.txt

# Ingest contracts (takes ~10-15 min, processes 510 contracts)
python ingestion/ingest_cuad.py --json-path cuad/CUADv1.json

# Or test with just 10 contracts first
python ingestion/ingest_cuad.py --json-path cuad/CUADv1.json --max-contracts 10
```

### Test It Out

```bash
# Check if everything's alive
curl http://localhost:8000/api/v1/health

# Analyze a contract
curl -X POST http://localhost:8000/api/v1/review \
  -H "Content-Type: application/json" \
  -d @examples/sample_contract.json

# Query for specific clause types
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "termination clause with 30 days notice",
    "top_k": 5
  }'
```

Or just open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API docs.

## API Endpoints

### `POST /api/v1/review`

Analyze a full contract

**Request:**

```json
{
  "contract_text": "This Agreement is entered into...",
  "contract_name": "Vendor Agreement - Acme Corp",
  "contract_type": "Vendor Agreement"
}
```

**Response:**

```json
{
  "contract_name": "Vendor Agreement - Acme Corp",
  "detected_clauses": [...],
  "risk_assessment": {
    "high_risk_count": 3,
    "medium_risk_count": 5,
    "low_risk_count": 12
  },
  "recommendations": [...],
  "approval_request_id": "uuid",
  "report_path": "reports/contract_review_uuid.pdf"
}
```

### `POST /api/v1/query`

Search for specific clause types

**Request:**

```json
{
  "query": "indemnification clause",
  "top_k": 10,
  "clause_types": ["Indemnity", "Liability"]
}
```

### `GET /api/v1/approvals/pending`

List pending approval requests

### `GET /api/v1/health`

Health check

## Project Structure

```
contract-agent/
├── app/
│   ├── agents/              # The AI squad
│   │   ├── clause_detector.py
│   │   ├── risk_reviewer.py
│   │   └── recommendation_agent.py
│   ├── rag/                 # Retrieval system
│   │   ├── retriever_local.py
│   │   └── retriever.py
│   ├── mcp_tools/           # Approval & reporting
│   │   ├── approval_request.py
│   │   └── report_generator.py
│   ├── api/                 # FastAPI routes
│   │   ├── routes.py
│   │   └── models.py
│   ├── services/            # Database, cache, orchestration
│   │   ├── orchestrator.py
│   │   ├── database.py
│   │   └── cache.py
│   └── main.py              # FastAPI app
├── ingestion/               # Data pipeline
│   ├── parser.py
│   ├── chunker.py
│   ├── embedder_local.py
│   └── ingest_cuad.py
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── examples/
│   └── sample_contract.json
├── requirements-light.txt   # Python dependencies
└── .env.example             # Config template
```

## Configuration

Key environment variables (see `.env.example`):

```bash
# Azure OpenAI (for GPT-4 inference)
USE_AZURE_OPENAI=true
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Qdrant Vector DB
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION_NAME=contract_clauses

# PostgreSQL
POSTGRES_HOST=postgres
POSTGRES_DB=contract_db
POSTGRES_USER=contract_user
POSTGRES_PASSWORD=contract_pass

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Models
LLM_MODEL=gpt-4-turbo-preview
CHUNK_SIZE=512
CHUNK_OVERLAP=50
```

## Performance

- **Ingestion**: ~5-10 minutes for full dataset (510 contracts)
- **Query latency**: ~200-500ms (embedding + vector search)
- **Full review**: ~10-20 seconds per contract (depends on length)
- **Accuracy**: Based on GPT-4 + RAG over expert-annotated data

## Troubleshooting

**Docker won't start?**

```bash
# Clean everything and restart
docker compose -f docker/docker-compose.yml down
docker system prune -a --volumes -f
docker compose -f docker/docker-compose.yml up -d
```

**Qdrant dimension mismatch?**
The system auto-detects and recreates collections with correct dimensions.

**Slow embeddings?**
Local model runs on CPU. For faster processing:

- Reduce batch size: `--batch-size 25`
- Or use GPU (requires CUDA setup)

**API returns 500 errors?**
Check logs: `docker compose -f docker/docker-compose.yml logs -f api`

## What's Next

Potential improvements (PRs welcome!):

- [ ] Fine-tune a smaller model on CUAD for faster inference
- [ ] Add support for PDF/DOCX upload (currently JSON only)
- [ ] Build a simple web UI (currently API-only)
- [ ] Add more clause types beyond CUAD's 41 categories
- [ ] Multi-language support (currently English only)
- [ ] Batch processing for multiple contracts
- [ ] Integration with DocuSign/PandaDoc

## Contributing

Found a bug? Have an idea? PRs and issues are welcome!

1. Fork it
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see [LICENSE](LICENSE) for details

## Acknowledgments

- **CUAD Dataset**: [The Atticus Project](https://www.atticusprojectai.org/cuad)
- **Sentence Transformers**: [UKPLab](https://www.sbert.net/)
- **Qdrant**: [Qdrant Vector Database](https://qdrant.tech/)

---

**Disclaimer**: This is an AI tool, not a lawyer. Always have actual legal counsel review important contracts. We're not responsible if you sign away your firstborn because you trusted a neural network.
