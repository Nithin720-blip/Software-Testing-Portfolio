import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import (
    auth_router,
    tournaments_router,
    teams_router,
    players_router,
    matches_router,
    scorecards_router,
    standings_router
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Production-grade T20 Cricket Match Management System designed for Software Testing Laboratory Evaluations. "
        "Demonstrates Equivalence Partitioning, Boundary Value Analysis, Decision Table Testing, State Transition Testing, "
        "and automated API verification with isolated test databases."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates & Static Files setup
base_dir = os.path.dirname(os.path.abspath(__file__))
templates_dir = os.path.join(base_dir, "templates")
os.makedirs(templates_dir, exist_ok=True)
templates = Jinja2Templates(directory=templates_dir)
app.mount("/static", StaticFiles(directory=os.path.join(base_dir, "static")), name="static")

# Register REST Routers
app.include_router(auth_router)
app.include_router(tournaments_router)
app.include_router(teams_router)
app.include_router(players_router)
app.include_router(matches_router)
app.include_router(scorecards_router)
app.include_router(standings_router)

@app.get("/", response_class=HTMLResponse)
def index_redirect():
    return RedirectResponse(url="/dashboard")

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_view(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "app_name": settings.APP_NAME,
            "version": "1.0.0",
            "format": "T20 (20 Overs / 120 Legal Balls)"
        }
    )


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "format": "T20",
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT
    }
