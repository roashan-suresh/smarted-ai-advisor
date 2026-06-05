from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.logging import setup_logging, logger
from app.api.v1 import chat, courses, health, admin, feedback
from app.db.session import get_pool, close_pool

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────
    logger.info("Starting DB connection pool...")
    get_pool()
    logger.info("DB connection pool ready.")
    yield
    # ── Shutdown ─────────────────────────────
    logger.info("Closing DB connection pool...")
    close_pool()
    logger.info("DB connection pool closed.")


_is_dev = settings.app_env != "production"

app = FastAPI(
    title="SmartED AI Advisor API",
    version="1.0.0",
    docs_url="/docs" if _is_dev else None,
    redoc_url="/redoc" if _is_dev else None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router, prefix="/api/v1")
app.include_router(courses.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(feedback.router, prefix="/api/v1")


@app.get("/")
def root():
    return {"service": "SmartED AI Advisor", "version": "1.0.0", "status": "running"}
