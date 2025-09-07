import time, uuid, logging, threading

from collections import defaultdict, deque
from typing import Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from fastapi import Request
from .metrics import HTTP_REQUESTS, HTTP_REQUEST_DURATION

log = logging.getLogger("app")


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        rid = uuid.uuid4().hex
        request.state.request_id = rid
        response = await call_next(request)
        response.headers["X-Request-ID"] = rid
        return response


class SimpleRateLimiter:
    def __init__(self, sub_limit=30, sub_window=300, ip_limit=100, ip_window=300):
        self.sub_limit = sub_limit
        self.sub_window = sub_window
        self.ip_limit = ip_limit
        self.ip_window = ip_window
        self.lock = threading.Lock()
        self.by_sub = defaultdict(deque)
        self.by_ip = defaultdict(deque)

    def _purge(self, dq: deque, now: float, window: int):
        while dq and (now - dq[0]) > window:
            dq.popleft()

    def allow(self, sub: str, ip: str, now: float) -> bool:
        with self.lock:
            dq_sub = self.by_sub[sub]
            dq_ip = self.by_ip[ip]
            self._purge(dq_sub, now, self.sub_window)
            self._purge(dq_ip, now, self.ip_window)
            if len(dq_sub) >= self.sub_limit or len(dq_ip) >= self.ip_limit:
                return False
            dq_sub.append(now)
            dq_ip.append(now)
            return True


def _extract_sub(request: Request) -> str:
    sub = getattr(getattr(request.state, "user", None), "sub", None)
    sub = sub or request.headers.get("X-Sub")
    return sub or "anon"


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter: Optional[SimpleRateLimiter] = None):
        super().__init__(app)
        self.limiter = limiter or SimpleRateLimiter()

    async def dispatch(self, request: Request, call_next):
        ip = request.client.host if request.client else "unknown"
        sub = _extract_sub(request)
        now = time.time()
        if not self.limiter.allow(sub, ip, now):
            return JSONResponse({"detail": "rate limit exceeded"}, status_code=429)
        return await call_next(request)


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        
        raw_path = request.url.path
        normalized_path = raw_path.rstrip('/') or '/'
        
        method = request.method
        status_label = "500"  # default en caso de excepción

        try:
            response = await call_next(request)
            status_label = str(response.status_code)
            return response
        except Exception as e:
            log.error(f"Request failed: {e}")
            raise
        finally:
            elapsed = time.perf_counter() - start
            
            # latencia 
            request.state.latency_ms = int(elapsed * 1000)
            
            HTTP_REQUESTS.labels(
                path=normalized_path, 
                method=method, 
                status=status_label
            ).inc()
            
            HTTP_REQUEST_DURATION.labels(
                path=normalized_path, 
                method=method, 
                status=status_label
            ).observe(elapsed)
            
            rid = getattr(request.state, "request_id", "-")
            log.info(
                "rid=%s %s %s %sms status=%s (raw_path=%s → normalized=%s)", 
                rid, method, raw_path, int(elapsed*1000), status_label, 
                raw_path, normalized_path
            )