"""
Signals API Routes
GET  /api/v1/signals              — List signals (filtered, paginated)
GET  /api/v1/signals/live         — Latest pipeline run signals
GET  /api/v1/signals/{signal_id}  — Full signal detail
POST /api/v1/signals/{signal_id}/outcome — Record outcome
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.signal_service import SignalService
from app.schemas.signal import (
    SignalCardSchema,
    SignalDetailSchema,
    SignalFilterParams,
    OutcomeCreateSchema,
    SentimentResultSchema,
    FalseBreakoutSchema,
    ReasoningReportSchema,
)
from app.schemas.base import PaginatedResponse, APIResponse

router = APIRouter()


def _parse_pipe(value: str | None) -> list[str] | None:
    """Convert pipe-separated DB string back to list."""
    if not value:
        return None
    return [v.strip() for v in value.split("|") if v.strip()]


def _signal_to_card(signal) -> SignalCardSchema:
    return SignalCardSchema(
        id=signal.id,
        ticker=signal.ticker,
        current_price=signal.current_price,
        breakout_pct=signal.breakout_pct,
        volume_ratio=signal.volume_ratio,
        raw_confidence=signal.raw_confidence,
        final_confidence=signal.final_confidence,
        false_breakout_probability=signal.false_breakout_probability,
        risk_label=signal.risk_label,
        sentiment_label=signal.sentiment_label,
        signal_rank=signal.signal_rank,
        status=signal.status,
        detected_at=signal.detected_at,
    )


def _signal_to_detail(signal) -> SignalDetailSchema:
    sentiment = None
    if signal.sentiment:
        s = signal.sentiment
        sentiment = SentimentResultSchema(
            bullish_pct=s.bullish_pct,
            bearish_pct=s.bearish_pct,
            neutral_pct=s.neutral_pct,
            article_count=s.article_count,
            reddit_mention_count=s.reddit_mention_count,
            sentiment_label=s.sentiment_label,
            top_catalysts=_parse_pipe(s.top_catalysts),
        )

    fb = None
    if signal.false_breakout:
        f = signal.false_breakout
        fb = FalseBreakoutSchema(
            false_breakout_probability=f.false_breakout_probability,
            risk_label=f.risk_label,
            volume_weakness_score=f.volume_weakness_score,
            volatility_instability_score=f.volatility_instability_score,
            sentiment_contradiction_score=f.sentiment_contradiction_score,
            risk_flags=_parse_pipe(f.risk_flags),
        )

    reasoning = None
    if signal.reasoning:
        r = signal.reasoning
        reasoning = ReasoningReportSchema(
            headline=r.headline,
            trust_reasons=_parse_pipe(r.trust_reasons),
            caution_reasons=_parse_pipe(r.caution_reasons),
            key_catalysts=_parse_pipe(r.key_catalysts),
            risk_summary=r.risk_summary,
            confidence_narrative=r.confidence_narrative,
            uncertainty_statement=r.uncertainty_statement,
            model_used=r.model_used,
        )

    return SignalDetailSchema(
        **_signal_to_card(signal).model_dump(),
        resistance_level=signal.resistance_level,
        momentum_score=signal.momentum_score,
        rsi=signal.rsi,
        sentiment=sentiment,
        false_breakout=fb,
        reasoning=reasoning,
    )


@router.get("", response_model=PaginatedResponse[SignalCardSchema])
async def list_signals(
    min_confidence: float = Query(0.0, ge=0.0, le=1.0),
    max_false_breakout: float = Query(1.0, ge=0.0, le=1.0),
    sentiment: str | None = Query(None),
    risk: str | None = Query(None),
    status: str = Query("active"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: str = Query("final_confidence"),
    db: AsyncSession = Depends(get_db),
):
    """List breakout signals with filtering and pagination."""
    filters = SignalFilterParams(
        min_confidence=min_confidence,
        max_false_breakout=max_false_breakout,
        sentiment=sentiment,
        risk=risk,
        status=status,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
    )
    service = SignalService(db)
    signals, total = await service.get_signals(filters)
    return PaginatedResponse(
        items=[_signal_to_card(s) for s in signals],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/live", response_model=List[SignalCardSchema])
async def get_live_signals(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get the most recent active signals (for the live dashboard)."""
    service = SignalService(db)
    signals = await service.get_latest_signals(limit=limit)
    return [_signal_to_card(s) for s in signals]


@router.get("/{signal_id}", response_model=SignalDetailSchema)
async def get_signal_detail(
    signal_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get the full signal detail including all nested agent outputs."""
    service = SignalService(db)
    signal = await service.get_signal_by_id(signal_id)
    if not signal:
        raise HTTPException(status_code=404, detail="Signal not found")
    return _signal_to_detail(signal)


@router.post("/{signal_id}/outcome", response_model=APIResponse)
async def record_signal_outcome(
    signal_id: str,
    outcome: OutcomeCreateSchema,
    db: AsyncSession = Depends(get_db),
):
    """Record the actual outcome of a signal for the confidence optimizer."""
    service = SignalService(db)
    result = await service.record_outcome(signal_id, outcome)
    if not result:
        raise HTTPException(status_code=404, detail="Signal not found")
    return APIResponse(success=True, message="Outcome recorded successfully")
