"""
Pipeline API Routes
POST /api/v1/pipeline/run          — Trigger a manual pipeline run
GET  /api/v1/pipeline/runs         — List all pipeline runs
GET  /api/v1/pipeline/runs/{id}    — Single run details
GET  /api/v1/pipeline/status       — Is the pipeline currently running?
"""
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.pipeline_service import PipelineService
from app.models.pipeline_run import PipelineRun
from app.schemas.pipeline import PipelineRunSchema, PipelineTriggerResponse, PipelineStatusResponse

router = APIRouter()

# Simple in-memory flag to prevent concurrent runs
_pipeline_running = False


@router.post("/run", response_model=PipelineTriggerResponse)
async def trigger_pipeline(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Manually trigger a full pipeline run.
    Runs asynchronously in background — returns immediately.
    """
    global _pipeline_running
    if _pipeline_running:
        raise HTTPException(
            status_code=409,
            detail="A pipeline run is already in progress. Please wait.",
        )

    async def _run():
        global _pipeline_running
        _pipeline_running = True
        try:
            service = PipelineService()
            await service.run_pipeline()
        finally:
            _pipeline_running = False

    background_tasks.add_task(_run)
    return PipelineTriggerResponse(
        run_id="pending",
        message="Pipeline run triggered successfully. Check /pipeline/status for updates.",
        status="triggered",
    )


@router.get("/status", response_model=PipelineStatusResponse)
async def pipeline_status(db: AsyncSession = Depends(get_db)):
    """Check if the pipeline is currently running and when it last ran."""
    result = await db.execute(
        select(PipelineRun)
        .order_by(desc(PipelineRun.triggered_at))
        .limit(1)
    )
    last_run = result.scalar_one_or_none()
    return PipelineStatusResponse(
        is_running=_pipeline_running,
        last_run_at=last_run.triggered_at if last_run else None,
        last_run_id=last_run.id if last_run else None,
    )


@router.get("/runs", response_model=List[PipelineRunSchema])
async def list_pipeline_runs(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List recent pipeline execution history."""
    result = await db.execute(
        select(PipelineRun).order_by(desc(PipelineRun.triggered_at)).limit(limit)
    )
    runs = result.scalars().all()
    return [PipelineRunSchema.model_validate(r) for r in runs]


@router.get("/runs/{run_id}", response_model=PipelineRunSchema)
async def get_pipeline_run(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get details for a specific pipeline run."""
    result = await db.execute(
        select(PipelineRun).where(PipelineRun.id == run_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Pipeline run not found")
    return PipelineRunSchema.model_validate(run)
