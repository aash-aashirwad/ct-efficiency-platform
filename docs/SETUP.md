# Setup Guide - CT Efficiency Platform

## Prerequisites

- Python 3.10 or higher
- Docker and Docker Compose
- Anthropic API key (free tier available at https://console.anthropic.com)

## Installation & Running

### Option 1: Docker Compose (Recommended)

**Step 1:** Get your Anthropic API key
- Visit https://console.anthropic.com
- Create an account or sign in
- Navigate to API Keys
- Create a new key

**Step 2:** Configure environment
```bash
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY to your key
nano .env
```

**Step 3:** Start services
```bash
docker-compose up --build
```

This will start:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Prometheus**: http://localhost:9090
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

**Step 4:** Verify health
```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "services": {
    "api": "healthy",
    "claude_api": "configured",
    "redis": "healthy",
    "database": "checking..."
  }
}
```

---

### Option 2: Local Development (Without Docker)

**Step 1:** Set up virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Step 2:** Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

**Step 3:** Configure environment
```bash
cp ../.env.example ../.env
# Edit .env and set ANTHROPIC_API_KEY
```

**Step 4:** Start the API
```bash
ANTHROPIC_API_KEY=your_key_here uvicorn app.main:app --reload
```

The API will be available at: http://localhost:8000

---

## Testing the API

### Using Interactive Docs
Open http://localhost:8000/docs in your browser. This provides a Swagger UI where you can test all endpoints interactively.

### Using cURL

#### 1. Health Check
```bash
curl http://localhost:8000/api/v1/health | jq
```

#### 2. Analyze an Image
First, download a sample image or create one:
```bash
# Create a test image
python3 -c "
from PIL import Image
import numpy as np
img = Image.fromarray(np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8))
img.save('test_image.png')
"

# Analyze it
curl -X POST "http://localhost:8000/api/v1/analyze-image" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_image.png"
```

Expected response:
```json
{
  "image_id": "img_1234567890",
  "findings": [
    {
      "finding_type": "high_variance",
      "confidence": 0.75,
      "description": "High intensity variance detected"
    }
  ],
  "processing_time_ms": 45.23,
  "feature_vector_size": 48
}
```

#### 3. Generate a Report
```bash
curl -X POST "http://localhost:8000/api/v1/generate-report" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PAT001",
    "findings": [
      {
        "finding_type": "nodule",
        "description": "Small 5mm nodule in right upper lobe",
        "confidence": 0.85
      }
    ],
    "patient_context": "50-year-old smoker"
  }'
```

Expected response:
```json
{
  "report_id": "uuid-here",
  "patient_id": "PAT001",
  "narrative": "Comprehensive medical report...",
  "structured_findings": {"nodule": 0.85},
  "generation_time_ms": 1523.45
}
```

---

## Performance Monitoring

### Prometheus Metrics
Access metrics at: http://localhost:9090

Key metrics to monitor:
- `ct_api_request_latency_seconds` - API response times
- `ct_image_analysis_duration_ms` - Image processing latency
- `ct_report_generation_duration_ms` - Report generation latency
- `ct_claude_tokens_total` - Claude API token usage
- `ct_cache_hits_total` - Cache effectiveness

### View Metrics Endpoint
```bash
curl http://localhost:8000/metrics
```

---

## Troubleshooting

### Docker Issues

**Port already in use**
```bash
# Find and stop conflicting container
docker ps
docker stop <container_id>
# Or change port in docker-compose.yml
```

**Database connection failed**
```bash
# Check PostgreSQL is running
docker-compose logs postgres

# Restart services
docker-compose down
docker-compose up --build
```

### API Issues

**Anthropic API key not set**
```bash
# Make sure ANTHROPIC_API_KEY is in .env
echo $ANTHROPIC_API_KEY
```

**Import errors when running locally**
```bash
# Verify virtual environment is activated
which python3  # Should show venv/bin/python3

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

---

## Next Steps

1. **Load real data**: Replace test images with actual CT DICOM files
2. **Optimize latency**: Monitor metrics, adjust model parameters
3. **Add authentication**: Implement API key validation for hospital integration
4. **Deploy to cloud**: Use provided Dockerfile for AWS/GCP/Azure deployment

---

## Performance Targets

Current MVP targets:
- Image analysis: <500ms per image
- Report generation: <2s (or <200ms with cache)
- Cache hit rate: >60% after warm-up
- API throughput: 100+ reports/hour

Monitor these via Prometheus and adjust as needed.

---

## Questions?

- Check API docs: http://localhost:8000/docs
- Review code comments in backend/app/modules/
- Check logs: `docker-compose logs -f api`