"""
Agents API Routes
GET /api/v1/agents/status           — Health and last run time of each agent
GET /api/v1/agents/weights          — Current confidence weights
GET /api/v1/agents/weights/history  — Weight evolution over time
"""
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.agents import (
    MarketScannerAgent,
    SentimentAgent,
    FalseBreakoutAgent,
    ConfidenceOptimizerAgent,
    ExplainabilityAgent,
)
from app.models.weight import ConfidenceWeight
from app.schemas.pipeline import AgentStatusResponse, AgentStatusSchema, PipelineStatusResponse, ConfidenceWeightSchema

router = APIRouter()

# Singleton agent instances (share with pipeline)
_agents = {
    "MarketScannerAgent": MarketScannerAgent(),
    "SentimentAgent": SentimentAgent(),
    "FalseBreakoutAgent": FalseBreakoutAgent(),
    "ConfidenceOptimizerAgent": ConfidenceOptimizerAgent(),
    "ExplainabilityAgent": ExplainabilityAgent(),
}


@router.get("/status", response_model=AgentStatusResponse)
async def get_agent_status():
    """Get health status and last run metrics for all 5 agents."""
    agent_statuses = [
        AgentStatusSchema(
            name=name,
            status=agent.status,
            last_duration_ms=agent.last_duration_ms if agent.last_duration_ms > 0 else None,
            error=agent.last_error,
        )
        for name, agent in _agents.items()
    ]
    return AgentStatusResponse(
        agents=agent_statuses,
        pipeline_status=PipelineStatusResponse(is_running=False),
    )


@router.get("/weights", response_model=ConfidenceWeightSchema | None)
async def get_active_weights(db: AsyncSession = Depends(get_db)):
    """Get the currently active confidence weight set."""
    result = await db.execute(
        select(ConfidenceWeight).where(ConfidenceWeight.is_active == True).limit(1)
    )
    weight = result.scalar_one_or_none()
    if not weight:
        return None
    return ConfidenceWeightSchema.model_validate(weight)


@router.get("/weights/history", response_model=List[ConfidenceWeightSchema])
async def get_weights_history(
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    """Get historical weight sets to see how the optimizer has evolved."""
    result = await db.execute(
        select(ConfidenceWeight).order_by(desc(ConfidenceWeight.created_at)).limit(limit)
    )
    weights = result.scalars().all()
    return [ConfidenceWeightSchema.model_validate(w) for w in weights]
