from app.routers.auth import router as auth_router
from app.routers.tournaments import router as tournaments_router
from app.routers.teams import router as teams_router
from app.routers.players import router as players_router
from app.routers.matches import router as matches_router
from app.routers.scorecards import router as scorecards_router
from app.routers.standings import router as standings_router

__all__ = [
    "auth_router",
    "tournaments_router",
    "teams_router",
    "players_router",
    "matches_router",
    "scorecards_router",
    "standings_router"
]
