from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from .api import routes_building, routes_dossier, routes_rules
from .config import get_settings
from .core.errors import register_exception_handlers
from .limiter import limiter
from .logger import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    is_prod = settings.env == "production"

    app = FastAPI(
        title="BâtiScan LU API",
        version="1.0.0",
        description="Address → sourced pre-assessment dossier (3D profile + applicable obligations).",
        docs_url=None if is_prod else "/docs",
        redoc_url=None if is_prod else "/redoc",
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(SlowAPIMiddleware)

    register_exception_handlers(app)

    app.include_router(routes_building.router, prefix="/api")
    app.include_router(routes_dossier.router, prefix="/api")
    app.include_router(routes_rules.router, prefix="/api")

    @app.get("/api/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok", "version": "1.0.0"}

    return app


app = create_app()
