# Azure OpenAI Setup Guide

## Overview

The system now supports **Azure OpenAI** for LLM calls (GPT-4) while continuing to use **standard OpenAI** for embeddings (text-embedding-3-small).

## Configuration

### 1. Edit your `.env` file

```bash
# Standard OpenAI API key (for embeddings)
OPENAI_API_KEY=sk-your-standard-openai-key

# Enable Azure OpenAI for LLM
USE_AZURE_OPENAI=true

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your-azure-openai-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=your-gpt4-deployment-name
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### 2. Required Information from Azure Portal

You need these values from your Azure OpenAI resource:

1. **AZURE_OPENAI_API_KEY**: 
   - Go to Azure Portal → Your OpenAI Resource → Keys and Endpoint
   - Copy either KEY 1 or KEY 2

2. **AZURE_OPENAI_ENDPOINT**: 
   - Same page as above
   - Copy the "Endpoint" URL (e.g., `https://your-resource.openai.azure.com/`)

3. **AZURE_OPENAI_DEPLOYMENT**: 
   - Go to Azure OpenAI Studio → Deployments
   - Copy the name of your GPT-4 deployment (e.g., `gpt-4-turbo`, `gpt-4-32k`)

4. **AZURE_OPENAI_API_VERSION**: 
   - Use `2024-02-15-preview` (default)
   - Or check Azure docs for latest version

## Example Configuration

### For Azure OpenAI

```bash
# .env file
OPENAI_API_KEY=sk-proj-abc123...  # Standard OpenAI for embeddings
USE_AZURE_OPENAI=true
AZURE_OPENAI_API_KEY=1234567890abcdef...
AZURE_OPENAI_ENDPOINT=https://my-company-openai.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4-turbo
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### For Standard OpenAI (default)

```bash
# .env file
OPENAI_API_KEY=sk-proj-abc123...
USE_AZURE_OPENAI=false
```

## What Uses What?

### Azure OpenAI (if enabled)
- ✅ **Clause Detection Agent** (GPT-4)
- ✅ **Risk Review Agent** (GPT-4)
- ✅ **Recommendation Agent** (GPT-4)

### Standard OpenAI (always)
- ✅ **Embeddings** (text-embedding-3-small)
- ✅ **RAG Retrieval** (embeddings)
- ✅ **Data Ingestion** (embeddings)

## Why This Setup?

**Azure OpenAI** doesn't currently support the `text-embedding-3-small` model, so we:
- Use **Azure OpenAI** for GPT-4 LLM calls (your Azure key)
- Use **Standard OpenAI** for embeddings (requires standard OpenAI key)

This hybrid approach gives you:
- ✅ Azure compliance and security for LLM
- ✅ Latest embedding models from OpenAI
- ✅ Best of both worlds

## Testing Your Setup

### 1. Test Azure Connection

```bash
python -c "
from openai import AzureOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv('AZURE_OPENAI_API_KEY'),
    azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
    api_version=os.getenv('AZURE_OPENAI_API_VERSION')
)

response = client.chat.completions.create(
    model=os.getenv('AZURE_OPENAI_DEPLOYMENT'),
    messages=[{'role': 'user', 'content': 'Hello'}],
    max_tokens=10
)

print('✅ Azure OpenAI connection successful!')
print(f'Response: {response.choices[0].message.content}')
"
```

### 2. Test Standard OpenAI (for embeddings)

```bash
python -c "
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

response = client.embeddings.create(
    model='text-embedding-3-small',
    input='Test text'
)

print('✅ Standard OpenAI embeddings working!')
print(f'Embedding dimension: {len(response.data[0].embedding)}')
"
```

### 3. Test Full System

```bash
# Start services
docker-compose -f docker/docker-compose.yml up -d

# Run test
python scripts/test_system.py
```

## Troubleshooting

### Error: "Resource not found"

**Problem**: Wrong deployment name

**Solution**: Check your deployment name in Azure OpenAI Studio → Deployments

### Error: "Invalid API key"

**Problem**: Wrong Azure API key

**Solution**: 
1. Go to Azure Portal → Your OpenAI Resource → Keys and Endpoint
2. Copy KEY 1 or KEY 2
3. Update `AZURE_OPENAI_API_KEY` in `.env`

### Error: "The API deployment for this resource does not exist"

**Problem**: Deployment name doesn't match

**Solution**: Make sure `AZURE_OPENAI_DEPLOYMENT` matches exactly the name in Azure Portal

### Error: "Invalid endpoint"

**Problem**: Wrong endpoint URL

**Solution**: 
1. Endpoint should end with `/` (e.g., `https://my-resource.openai.azure.com/`)
2. Don't include `/openai/deployments/...` in the endpoint

### Embeddings still failing

**Problem**: Standard OpenAI key not set

**Solution**: You need **both** keys:
- `OPENAI_API_KEY` for embeddings (standard OpenAI)
- `AZURE_OPENAI_API_KEY` for LLM (Azure)

## Cost Considerations

### Azure OpenAI Pricing
- GPT-4 Turbo: ~$0.01 per 1K input tokens, ~$0.03 per 1K output tokens
- Billed through your Azure subscription

### Standard OpenAI Pricing
- text-embedding-3-small: ~$0.00002 per 1K tokens
- Very cheap for embeddings

### Typical Contract Review
- **LLM tokens**: ~5,000-10,000 tokens per contract
- **Embedding tokens**: ~500-1,000 tokens per contract
- **Estimated cost**: ~$0.10-0.30 per contract review

## Security Best Practices

1. **Never commit `.env` file** (already in .gitignore)
2. **Use Azure Key Vault** for production
3. **Rotate keys regularly**
4. **Use managed identities** when possible
5. **Monitor usage** in Azure Portal

## Migration from Standard OpenAI

If you're currently using standard OpenAI:

1. Keep your existing `.env` as backup
2. Add Azure settings to `.env`
3. Set `USE_AZURE_OPENAI=true`
4. Test with sample contract
5. If issues, set `USE_AZURE_OPENAI=false` to rollback

## Support

### Azure OpenAI Documentation
- https://learn.microsoft.com/en-us/azure/ai-services/openai/

### OpenAI API Documentation
- https://platform.openai.com/docs/

### Check Logs
```bash
docker-compose -f docker/docker-compose.yml logs -f api
```

---

**Last Updated**: 2024-05-01  
**Version**: 1.1.0 (Azure OpenAI Support)
