"""GigShield Backend — FastAPI Main Application."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import auth, workers, policies, claims, payouts, disruptions, mock

settings = get_settings()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gigshield")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🛡️ GigShield Backend starting up...")

    
    try:
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
        from app.services.disruption_engine import run_scheduled_check

        scheduler = AsyncIOScheduler()
        scheduler.add_job(run_scheduled_check, "interval", minutes=15, id="disruption_check")
        scheduler.start()
        logger.info("⏰ Disruption engine scheduler started (every 15 min)")
        app.state.scheduler = scheduler
    except Exception as e:
        logger.warning(f"Could not start scheduler: {e}")

    
    try:
        import redis.asyncio as aioredis
        app.state.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        await app.state.redis.ping()
        logger.info("🔴 Redis connected")
    except Exception as e:
        logger.warning(f"Redis not available: {e}")
        app.state.redis = None

    yield

    
    logger.info("GigShield Backend shutting down...")
    if hasattr(app.state, "scheduler"):
        app.state.scheduler.shutdown()
    if hasattr(app.state, "redis") and app.state.redis:
        await app.state.redis.close()


app = FastAPI(
    title="GigShield API",
    description="AI-powered parametric income insurance for gig delivery partners",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(workers.router)
app.include_router(policies.router)
app.include_router(claims.router)
app.include_router(payouts.router)
app.include_router(disruptions.router)
app.include_router(mock.router)


@app.get("/")
async def root():
    return {
        "app": "GigShield",
        "version": "1.0.0",
        "tagline": "Your income, protected.",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "backend"}
