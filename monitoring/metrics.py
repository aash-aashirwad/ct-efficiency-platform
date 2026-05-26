from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Response

# Request metrics
request_count = Counter(
    'ct_api_requests_total',
    'Total API requests',
    ['method', 'endpoint', 'status']
)

request_latency = Histogram(
    'ct_api_request_latency_seconds',
    'API request latency in seconds',
    ['endpoint'],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.0)
)

# Image analysis metrics
image_analysis_time = Histogram(
    'ct_image_analysis_duration_ms',
    'Image analysis processing time in milliseconds',
    buckets=(100, 200, 500, 1000, 2000)
)

image_analysis_count = Counter(
    'ct_image_analysis_total',
    'Total images analyzed'
)

# Report generation metrics
report_generation_time = Histogram(
    'ct_report_generation_duration_ms',
    'Report generation time in milliseconds',
    buckets=(500, 1000, 2000, 5000, 10000)
)

report_count = Counter(
    'ct_reports_generated_total',
    'Total reports generated'
)

claude_tokens_used = Counter(
    'ct_claude_tokens_total',
    'Total tokens used with Claude API',
    ['token_type']
)

cache_hits = Counter(
    'ct_cache_hits_total',
    'Total cache hits'
)

cache_misses = Counter(
    'ct_cache_misses_total',
    'Total cache misses'
)

# Service health
active_connections = Gauge(
    'ct_active_connections',
    'Active database/Redis connections'
)


def get_metrics():
    """Return Prometheus metrics."""
    return Response(content=generate_latest(), media_type="text/plain")