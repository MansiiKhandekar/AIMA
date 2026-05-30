"""
API v1 master router — registers all sub-routers.
"""
from fastapi import APIRouter

from app.api.v1 import signals, pipeline, agents, watchlist, analytics, market_scanner, false_breakout, explainability

api_router = APIRouter()

api_router.include_router(signals.router,   prefix="/signals",   tags=["Signals"])
api_router.include_router(pipeline.router,  prefix="/pipeline",  tags=["Pipeline"])
api_router.include_router(agents.router,    prefix="/agents",    tags=["Agents"])
api_router.include_router(watchlist.router, prefix="/watchlist", tags=["Watchlist"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(market_scanner.router, prefix="/market-scanner", tags=["Market Scanner"])
api_router.include_router(false_breakout.router, prefix="/false-breakout", tags=["False Breakout"])
api_router.include_router(explainability.router, prefix="/explainability", tags=["Explainability"])



