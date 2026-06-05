"""FastAPI entry point for the Krishi Mitra backend.

Run locally:   uvicorn app.main:app --reload
Run in Docker: uvicorn app.main:app --host 0.0.0.0 --port 8000
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.config import get_settings
from app.middleware.error_handler import (
    RequestContextMiddleware, register_exception_handlers,
)
from app.observability import init_observability

settings = get_settings()

# Observability bootstrap MUST run before FastAPI() so Sentry's
# instrumentation patches the relevant libs at import time. Logging is
# also configured here so every line below uses the request_id format.
init_observability()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered farming assistant for Uttar Pradesh farmers.",
)

# RequestContextMiddleware MUST be added BEFORE CORS so the request_id
# contextvar is set when any later middleware (incl. CORS preflight
# responses) runs.
app.add_middleware(RequestContextMiddleware)

# CORS lets the mobile app and web dashboard (different origins) call the API.
# allow_origin_regex covers any dev origin on localhost/127.0.0.1 on any port
# (Next.js falls back to 3001/3002 if 3000 is busy; some browsers send the
# origin as 127.0.0.1 even when the address bar shows localhost). For real
# deployments the explicit CORS_ORIGINS list still wins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve pest report photos so the admin dashboard can render them.
# The path matches how pest.py writes photo_url: "/uploads/pest_photos/{name}".
_uploads = Path("/app/data/uploads")
_uploads.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(_uploads)), name="uploads")

# Mount all version-1 endpoints under /api/v1.
app.include_router(api_router)

# Catch-all exception handlers — installed AFTER include_router so they
# wrap every route. All unhandled exceptions return RFC 7807 JSON +
# write to the observability sink.
register_exception_handlers(app)


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Friendly landing response so hitting the bare URL is not a 404."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/v1/health",
    }
