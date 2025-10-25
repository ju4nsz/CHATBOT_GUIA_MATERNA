import os
from fastapi import FastAPI
from app.api.routes_chat import router as chat_router
from app.api.routes_health import router as health_router
from app.api.routes_auth import router as auth_router
from app.api.routes_metrics import router as metrics_router
from app.api.routes_paciente import router as paciente_router
from app.core.services.llm_client import build_llm
from fastapi import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app.core.metrics.middlewares import RequestIDMiddleware, MetricsMiddleware, RateLimitMiddleware

app = FastAPI(title="Prenatal Assistant API (MVP)")

# Middlewares
app.add_middleware(MetricsMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(RequestIDMiddleware)

# Routers
app.include_router(health_router)
app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(metrics_router)
app.include_router(paciente_router)

@app.on_event("startup")
def _init_llm():
    if os.getenv("USE_LLM", "false").lower() == "true":
        from app.core.services.llm_client import build_llm, generate_reply_llm
        build_llm()
        try:
            generate_reply_llm("Di 'listo' en una oración.")
        except Exception:
            pass