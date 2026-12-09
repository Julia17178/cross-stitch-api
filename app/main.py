"""FastAPI application entry point for the Cross-Stitch Catalog API."""

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, HTTPException, Request

from app.core.config import Settings
from app.core.error_handlers import register_error_handlers
from app.routers import floss, patterns
from app.schemas.problem_details import PATTERN_NOT_FOUND_RESPONSE
from app.services.floss_service import InMemoryFlossService
from app.services.pattern_service import InMemoryPatternService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cross_stitch_api")

HEALTH_CHECK_COUNT = 0


def init_app_state(application: FastAPI) -> None:
    """Attach settings and isolated service instances to application state."""
    application.state.settings = Settings()
    floss_service = InMemoryFlossService()
    application.state.floss_service = floss_service
    application.state.pattern_service = InMemoryPatternService(floss_service)


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Initialize settings and services at application startup."""
    init_app_state(application)
    yield


app = FastAPI(
    title="Cross-Stitch Catalog API",
    description=(
        "An API designed for craft hobbyists and pattern designers to organize "
        "cross-stitch charts, validate fabric constraints, and track leftover DMC floss."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

init_app_state(app)
register_error_handlers(app)


@app.get("/", tags=["System"], summary="Introduce the API")
def read_root() -> dict[str, str]:
    """Return a public welcome message and documentation link."""
    return {
        "message": "Welcome to the Cross-Stitch Catalog API",
        "docs": "/docs",
    }


@app.get("/health", tags=["System"], summary="Health Check")
def health_check(request: Request) -> dict[str, object]:
    """Report service status, request counter, and active feature flags."""
    global HEALTH_CHECK_COUNT
    HEALTH_CHECK_COUNT += 1

    app_settings: Settings = request.app.state.settings
    calc_enabled = app_settings.ENABLE_FABRIC_CALCULATOR
    timer_enabled = app_settings.ENABLE_STITCH_TIMER

    logger.info(
        f"Health check #{HEALTH_CHECK_COUNT} | fabric_calc={calc_enabled}, stitch_timer={timer_enabled}"
    )

    return {
        "status": "healthy",
        "message": "Confirm that the API process is running.",
        "fabric_calculator_enabled": calc_enabled,
        "stitch_timer_enabled": timer_enabled,
        "health_check_count": HEALTH_CHECK_COUNT,
    }


@app.get(
    "/patterns/fabric-calculator",
    tags=["Tools"],
    summary="Calculate Required Fabric Size",
    responses={404: PATTERN_NOT_FOUND_RESPONSE},
)
def get_fabric_calculation(request: Request) -> dict[str, str]:
    """Return fabric calculator status when feature flag is enabled."""
    if not request.app.state.settings.ENABLE_FABRIC_CALCULATOR:
        raise HTTPException(
            status_code=404,
            detail="Feature flag 'ENABLE_FABRIC_CALCULATOR' is disabled.",
        )
    return {"message": "Fabric canvas calculator functionality coming soon!"}


@app.get(
    "/patterns/stitch-timer",
    tags=["Tools"],
    summary="Estimate Project Completion Time",
    responses={404: PATTERN_NOT_FOUND_RESPONSE},
)
def get_stitch_timer(request: Request) -> dict[str, str]:
    """Return stitch timer status when feature flag is enabled."""
    if not request.app.state.settings.ENABLE_STITCH_TIMER:
        raise HTTPException(
            status_code=404,
            detail="Feature flag 'ENABLE_STITCH_TIMER' is disabled.",
        )
    return {"message": "Stitch completion timer functionality coming soon!"}


app.include_router(patterns.router, prefix="/patterns", tags=["Patterns"])
app.include_router(floss.router, prefix="/floss", tags=["Floss"])
