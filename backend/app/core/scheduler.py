"""
AMIA — Background Scheduler
APScheduler jobs for periodic pipeline execution.
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings

scheduler = AsyncIOScheduler()


async def _run_pipeline_job():
    """Triggered periodically — runs the full agent pipeline."""
    try:
        from app.services.pipeline_service import PipelineService
        service = PipelineService()
        result = await service.run_pipeline()
        print(f"[Scheduler] Pipeline complete — {result.get('signals_found', 0)} signals found.")
    except Exception as e:
        print(f"[Scheduler] Pipeline error: {e}")


def start_scheduler():
    scheduler.add_job(
        _run_pipeline_job,
        trigger=IntervalTrigger(minutes=settings.PIPELINE_INTERVAL_MINUTES),
        id="market_pipeline",
        name="Market Intelligence Pipeline",
        replace_existing=True,
    )
    scheduler.start()
    print(f"[Scheduler] Started — pipeline runs every {settings.PIPELINE_INTERVAL_MINUTES} min.")


def stop_scheduler():
    scheduler.shutdown(wait=False)
    print("[Scheduler] Stopped.")
