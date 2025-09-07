from prometheus_client import Counter, Summary

HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["path", "method", "status"],
)

HTTP_REQUEST_DURATION = Summary(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["path", "method", "status"],
)
