# CT Efficiency Platform

Optimizing CT scan workflows through Gen AI, LLMs, and data science.

## 🎯 Goals

- **Reduce inference latency** for medical image analysis
- **Automate report generation** using Claude API with prompt caching
- **Speed up document processing** with OCR and intelligent extraction
- **Enable hospital integration** via REST API

## 🏗️ Architecture

- **Backend**: FastAPI (async, low-latency)
- **Image Analysis**: scikit-learn + OpenCV
- **Report Generation**: Anthropic Claude API with prompt caching
- **Caching**: Redis (for latency optimization)
- **Database**: PostgreSQL (audit trail, metadata)
- **Monitoring**: Prometheus + Grafana (latency tracking)

## 📋 Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Anthropic API key (get one at https://console.anthropic.com)

## 🚀 Quick Start

### 1. Clone & Setup

```bash
cd ct-efficiency-platform
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Run with Docker Compose

```bash
docker-compose up --build
```

This starts:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### 3. Test Health Endpoint

```bash
curl http://localhost:8000/api/v1/health
```

## 📡 API Endpoints

### Health & Status
- `GET /api/v1/health` - Health check with service status
- `GET /api/v1/status` - Detailed platform status

### Image Analysis
- `POST /api/v1/analyze-image` - Analyze single CT image
- `POST /api/v1/analyze-batch` - Batch analyze multiple images

### Report Generation
- `POST /api/v1/generate-report` - Generate medical report from findings
- `POST /api/v1/validate-report` - Validate report format

## 📊 Monitoring

View real-time metrics at: http://localhost:9090

Key metrics:
- `ct_api_request_latency_seconds` - API latency
- `ct_image_analysis_duration_ms` - Image processing time
- `ct_report_generation_duration_ms` - Report generation time
- `ct_claude_tokens_total` - Claude API token usage
- `ct_cache_hits_total` - Cache hit rate

## 🧪 Development

### Run Tests

```bash
cd backend
pytest tests/
```

### Local Development (without Docker)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 📈 Performance Targets

- **Image Analysis**: <500ms per image
- **Report Generation**: <2s per report (or <200ms with cache)
- **Document Processing**: <1s per document
- **Cache Hit Rate**: >60% after warm-up

## 🔧 Tech Stack

| Component | Tech |
|-----------|------|
| API Framework | FastAPI |
| Image Analysis | scikit-learn, OpenCV |
| Report Generation | Anthropic Claude API |
| Caching | Redis |
| Database | PostgreSQL |
| Monitoring | Prometheus |
| Containerization | Docker |

## 📁 Project Structure

```
ct-efficiency-platform/
├── backend/
│   ├── app/
│   │   ├── api/routes/           # REST endpoints
│   │   ├── modules/              # Business logic
│   │   └── utils/                # Utilities
│   ├── tests/                    # Unit & integration tests
│   └── requirements.txt
├── monitoring/                    # Prometheus config
├── docs/                         # API docs
├── docker-compose.yml
├── Dockerfile
└── .env.example
```

## 🚧 Roadmap

### Phase 1 (MVP) ✅
- [x] FastAPI skeleton
- [x] Image analysis (scikit-learn)
- [x] Claude API integration with prompt caching
- [x] Health endpoints
- [x] Prometheus monitoring setup

### Phase 2 (Optimization)
- [ ] Redis caching layer
- [ ] Async job queue (Celery)
- [ ] Document processing (OCR)
- [ ] Grafana dashboard
- [ ] Advanced error handling

### Phase 3 (Production)
- [ ] Database audit trail
- [ ] Authentication & API keys
- [ ] Comprehensive test suite
- [ ] Cloud deployment (AWS/GCP/Azure)
- [ ] Fine-tuning on proprietary datasets

## 📝 License

MIT

## 🤝 Contributing

Solo project for now. Future contributions welcome!

---

**Questions?** Check the API docs at `/docs` when running the server.