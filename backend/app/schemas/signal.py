"""
Signal-related Pydantic schemas — request/response models for the signals API.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import Field

from app.schemas.base import AMIABaseModel


# ── Nested schemas ────────────────────────────────────────────────────────────

class SentimentResultSchema(AMIABaseModel):
    bullish_pct: float
    bearish_pct: float
    neutral_pct: float
    article_count: int
    reddit_mention_count: int
    sentiment_label: str
    top_catalysts: Optional[List[str]] = None


class FalseBreakoutSchema(AMIABaseModel):
    false_breakout_probability: float
    risk_label: str
    volume_weakness_score: float
    volatility_instability_score: float
    sentiment_contradiction_score: float
    risk_flags: Optional[List[str]] = None


class ReasoningReportSchema(AMIABaseModel):
    headline: str
    trust_reasons: Optional[List[str]] = None
    caution_reasons: Optional[List[str]] = None
    key_catalysts: Optional[List[str]] = None
    risk_summary: Optional[str] = None
    confidence_narrative: Optional[str] = None
    uncertainty_statement: Optional[str] = None
    model_used: str


# ── Main Signal Schemas ───────────────────────────────────────────────────────

class SignalCardSchema(AMIABaseModel):
    """Compact signal schema for the dashboard card list."""
    id: str
    ticker: str
    current_price: float
    breakout_pct: float
    volume_ratio: float
    raw_confidence: float
    final_confidence: float
    false_breakout_probability: float
    risk_label: str
    sentiment_label: str
    signal_rank: Optional[int] = None
    status: str
    detected_at: datetime


class SignalDetailSchema(SignalCardSchema):
    """Full signal schema with all nested agent outputs."""
    resistance_level: float
    momentum_score: float
    rsi: Optional[float] = None
    sentiment: Optional[SentimentResultSchema] = None
    false_breakout: Optional[FalseBreakoutSchema] = None
    reasoning: Optional[ReasoningReportSchema] = None


class SignalFilterParams(AMIABaseModel):
    """Query parameter schema for filtering signals."""
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    max_false_breakout: float = Field(default=1.0, ge=0.0, le=1.0)
    sentiment: Optional[str] = None       # BULLISH | BEARISH | NEUTRAL | MIXED
    risk: Optional[str] = None             # LOW | MEDIUM | HIGH | CRITICAL
    status: str = "active"
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    sort_by: str = "final_confidence"


class OutcomeCreateSchema(AMIABaseModel):
    """Record a signal outcome (was it correct?)."""
    price_24h: Optional[float] = None
    price_72h: Optional[float] = None
    price_7d: Optional[float] = None
    was_correct: Optional[bool] = None
    actual_move_pct: Optional[float] = None
