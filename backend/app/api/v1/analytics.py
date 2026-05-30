"""
Analytics API Routes
GET /api/v1/analytics/summary               — Overall system performance summary
GET /api/v1/analytics/accuracy              — Signal accuracy over time
GET /api/v1/analytics/false-breakout-calibration — Model calibration metrics
GET /api/v1/sentiment/{ticker}              — Latest sentiment for a ticker
"""
from fastapi import APIRouter, Depends, Path
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.signal import BreakoutSignal
from app.models.outcome import SignalOutcome
from app.models.sentiment import SentimentResult as SentimentResultModel
from app.schemas.analytics import AccuracyMetric, AnalyticsSummary
from app.schemas.signal import SentimentResultSchema

router = APIRouter()


@router.get("/summary")
async def get_analytics_summary(db: AsyncSession = Depends(get_db)):
    """
    High-level summary of system performance.
    TODO (Phase 4): Implement full analytics aggregation.
    """
    total_result = await db.execute(select(func.count()).select_from(BreakoutSignal))
    total = total_result.scalar_one()

    outcome_result = await db.execute(
        select(func.count()).select_from(SignalOutcome).where(
            SignalOutcome.was_correct == True
        )
    )
    correct = outcome_result.scalar_one()

    total_with_outcome_result = await db.execute(
        select(func.count()).select_from(SignalOutcome).where(
            SignalOutcome.was_correct.isnot(None)
        )
    )
    total_with_outcome = total_with_outcome_result.scalar_one()

    accuracy = round(correct / total_with_outcome, 4) if total_with_outcome > 0 else 0.0

    return {
        "total_signals_all_time": total,
        "signals_with_outcome": total_with_outcome,
        "overall_accuracy": accuracy,
        "message": "Full analytics available in Phase 4",
    }


@router.get("/accuracy")
async def get_accuracy_metrics(db: AsyncSession = Depends(get_db)):
    """
    Signal accuracy broken down by time period.
    TODO (Phase 4): Add 7d / 30d / 90d bucketing.
    """
    return {
        "message": "Accuracy metrics — implemented in Phase 4",
        "periods": ["7d", "30d", "90d"],
    }


@router.get("/false-breakout-calibration")
async def get_false_breakout_calibration(db: AsyncSession = Depends(get_db)):
    """
    Compare predicted false breakout probability vs actual outcomes.
    TODO (Phase 4): Bucket signals by FB probability and compare to actual false rate.
    """
    return {
        "message": "False breakout calibration — implemented in Phase 4",
        "buckets": ["0-25%", "25-50%", "50-75%", "75-100%"],
    }


@router.get("/sentiment/{ticker}", response_model=SentimentResultSchema | None)
async def get_ticker_sentiment(
    ticker: str = Path(..., description="Stock ticker symbol"),
    db: AsyncSession = Depends(get_db),
):
    """Get the most recent sentiment analysis for a ticker."""
    result = await db.execute(
        select(SentimentResultModel)
        .where(SentimentResultModel.ticker == ticker.upper())
        .order_by(desc(SentimentResultModel.created_at))
        .limit(1)
    )
    sentiment = result.scalar_one_or_none()
    if not sentiment:
        return None

    def parse_pipe(val):
        return [v.strip() for v in val.split("|") if v.strip()] if val else None

    return SentimentResultSchema(
        bullish_pct=sentiment.bullish_pct,
        bearish_pct=sentiment.bearish_pct,
        neutral_pct=sentiment.neutral_pct,
        article_count=sentiment.article_count,
        reddit_mention_count=sentiment.reddit_mention_count,
        sentiment_label=sentiment.sentiment_label,
        top_catalysts=parse_pipe(sentiment.top_catalysts),
    )
