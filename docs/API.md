# API Documentation - CT Efficiency Platform

Base URL: `http://localhost:8000/api/v1`

## Endpoints

### Health & Monitoring

#### GET /health
Health check endpoint for monitoring and hospital system integration.

**Response** (200 OK):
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

#### GET /status
Detailed status information.

**Response** (200 OK):
```json
{
  "service": "CT Efficiency Platform",
  "version": "0.1.0",
  "debug": false,
  "claude_model": "claude-3-5-sonnet-20241022"
}
```

---

### Image Analysis

#### POST /analyze-image
Analyze a single CT image and extract findings.

**Request**:
- Content-Type: `multipart/form-data`
- Body: File upload (`file`)

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| file | file | Yes | CT image (DICOM, PNG, JPG, etc.) |

**Response** (200 OK):
```json
{
  "image_id": "img_1716370800123",
  "findings": [
    {
      "finding_type": "high_variance",
      "confidence": 0.75,
      "description": "High intensity variance detected"
    }
  ],
  "processing_time_ms": 123.45,
  "feature_vector_size": 48
}
```

**Errors**:
- 400 Bad Request: Invalid image format
- 500 Internal Server Error: Processing failed

---

#### POST /analyze-batch
Analyze multiple CT images in a single request.

**Request**:
- Content-Type: `multipart/form-data`
- Body: Multiple file uploads (`files`)

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| files | file[] | Yes | Multiple CT images |

**Response** (200 OK):
```json
{
  "batch_id": "batch_001",
  "total_images": 3,
  "results": [
    {
      "image_id": "img_001",
      "findings": [...],
      "processing_time_ms": 123.45,
      "feature_vector_size": 48
    }
  ]
}
```

---

### Report Generation

#### POST /generate-report
Generate a medical report from CT findings using Claude AI.

Uses **prompt caching** for latency optimization:
- System prompt is cached (ephemeral)
- Identical findings reuse cached prompts
- Expected latency: <2s per report (<200ms with cache hits)

**Request**:
```json
{
  "patient_id": "PAT001",
  "findings": [
    {
      "finding_type": "nodule",
      "description": "Small 5mm nodule in right upper lobe",
      "confidence": 0.85
    },
    {
      "finding_type": "consolidation",
      "description": "Bilateral consolidation in lower lobes",
      "confidence": 0.92
    }
  ],
  "patient_context": "50-year-old smoker, history of pneumonia"
}
```

**Request Schema**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| patient_id | string | Yes | Unique patient identifier |
| findings | Finding[] | Yes | Array of detected findings |
| patient_context | string | No | Additional clinical context |

**Finding Schema**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| finding_type | string | Yes | Type of finding (nodule, consolidation, etc.) |
| description | string | Yes | Detailed finding description |
| confidence | number | Yes | Confidence score (0.0-1.0) |

**Response** (200 OK):
```json
{
  "report_id": "123e4567-e89b-12d3-a456-426614174000",
  "patient_id": "PAT001",
  "narrative": "CLINICAL FINDINGS:\n\nThe patient is a 50-year-old with significant smoking history. CT examination reveals...\n\nIMPRESSION:\n1. Small 5mm nodule in the right upper lobe, likely benign given morphology\n2. Bilateral lower lobe consolidation concerning for pneumonia\n\nRECOMMENDATIONS:\n- Follow-up chest X-ray in 3 months\n- Consider antibiotic therapy for consolidation",
  "structured_findings": {
    "nodule": 0.85,
    "consolidation": 0.92
  },
  "generation_time_ms": 1523.45
}
```

**Errors**:
- 400 Bad Request: Invalid findings format
- 500 Internal Server Error: Claude API error

---

#### POST /validate-report
Validate a generated report for format and medical content compliance.

**Request**:
```json
{
  "report_id": "123e4567-e89b-12d3-a456-426614174000",
  "patient_id": "PAT001",
  "narrative": "CLINICAL FINDINGS: ...",
  "structured_findings": {"nodule": 0.85},
  "generation_time_ms": 1523.45
}
```

**Response** (200 OK):
```json
{
  "is_valid": true,
  "report_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

---

## Data Models

### Finding
Represents a single finding detected in CT analysis.

```typescript
{
  finding_type: string;      // Type: "nodule", "consolidation", etc.
  confidence: number;         // 0.0 to 1.0
  description: string;        // Clinical description
}
```

### ImageAnalysisResponse
Response from image analysis endpoint.

```typescript
{
  image_id: string;           // Unique image ID
  findings: Finding[];        // Detected findings
  processing_time_ms: number; // Processing duration
  feature_vector_size: number; // Number of extracted features
}
```

### MedicalReport
Complete medical report.

```typescript
{
  report_id: string;           // Unique report ID
  patient_id: string;          // Patient identifier
  narrative: string;           // Full narrative report
  structured_findings: {       // Structured findings
    [key: string]: number;     // finding_type -> confidence
  };
  generation_time_ms: number;  // Generation time
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error description"
}
```

### Common Status Codes

| Code | Meaning |
|------|----------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 422 | Unprocessable Entity (validation error) |
| 500 | Internal Server Error (processing failed) |

---

## Rate Limiting & Performance

### Current Limits (MVP)
- No rate limiting enabled
- Recommended: <10 concurrent requests per instance

### Latency Benchmarks
- Image analysis: 100-500ms
- Report generation: 1000-2000ms (or 100-200ms cached)
- Batch analysis: 50ms + (100ms per image)

---

## Authentication (Future)

Future versions will add:
- API key authentication
- FHIR compliance
- HIPAA audit logging

---

## Code Examples

### Python - Analyze Image
```python
import httpx
from pathlib import Path

client = httpx.Client(base_url="http://localhost:8000/api/v1")

with open("ct_scan.png", "rb") as f:
    response = client.post(
        "/analyze-image",
        files={"file": f}
    )
    result = response.json()
    print(f"Findings: {result['findings']}")
    print(f"Processing time: {result['processing_time_ms']}ms")
```

### Python - Generate Report
```python
import httpx

client = httpx.Client(base_url="http://localhost:8000/api/v1")

report_request = {
    "patient_id": "PAT001",
    "findings": [
        {
            "finding_type": "nodule",
            "description": "5mm nodule in RUL",
            "confidence": 0.85
        }
    ],
    "patient_context": "50-year-old smoker"
}

response = client.post("/generate-report", json=report_request)
report = response.json()
print(f"Report:\n{report['narrative']}")
print(f"Generation time: {report['generation_time_ms']}ms")
```

### JavaScript/TypeScript
```javascript
const API_BASE = "http://localhost:8000/api/v1";

// Analyze image
async function analyzeImage(file) {
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await fetch(`${API_BASE}/analyze-image`, {
    method: "POST",
    body: formData
  });
  
  return response.json();
}

// Generate report
async function generateReport(patientId, findings) {
  const response = await fetch(`${API_BASE}/generate-report`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_id: patientId,
      findings: findings
    })
  });
  
  return response.json();
}
```

---

## Monitoring

View real-time metrics at: http://localhost:9090

Key metrics:
- `ct_api_request_latency_seconds` - API response time distribution
- `ct_image_analysis_duration_ms` - Image analysis latency
- `ct_report_generation_duration_ms` - Report generation latency
- `ct_claude_tokens_total` - Claude API token consumption

---

Last Updated: 2024