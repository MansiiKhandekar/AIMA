"""
False Breakout Detection Agent — Schemas ⭐ CRITICAL AGENT
Typed input/output models for false breakout analysis.
"""
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


# ── Pipeline / Internal Agent Schemas ──────────────────────────────────────────

class FalseBreakoutInput(BaseModel):
    ticker: str
    volume_ratio: float
    momentum_score: float
    rsi: Optional[float] = None
    sentiment_label: str = "NEUTRAL"
    bullish_pct: float = 0.5


class FalseBreakoutAnalysisResult(BaseModel):
    ticker: str

    false_breakout_probability: float = Field(..., ge=0.0, le=1.0,
        description="Probability this is a false breakout (0=genuine, 1=false)")
    risk_label: str  # LOW | MEDIUM | HIGH | CRITICAL

    volume_weakness_score: float = Field(..., ge=0.0, le=1.0,
        description="0=strong volume, 1=very weak volume")
    volatility_instability_score: float = Field(..., ge=0.0, le=1.0,
        description="0=clean price action, 1=chaotic/reversal pattern")
    sentiment_contradiction_score: float = Field(..., ge=0.0, le=1.0,
        description="0=sentiment supports breakout, 1=contradicts it")

    risk_flags: List[str] = []


class FalseBreakoutAgentOutput(BaseModel):
    false_breakout_scores: dict[str, FalseBreakoutAnalysisResult]
    high_risk_count: int


# ── API Endpoint Request/Response Schemas ──────────────────────────────────────

class FalseBreakoutRequest(BaseModel):
    """API Request to analyze false breakout risk on a specific ticker."""
    ticker: str = Field(..., description="Stock symbol (e.g. AAPL, RELIANCE.NS)")
    breakout_confidence_score: int = Field(..., ge=0, le=100, description="Breakout confidence score from 0 to 100")

    @field_validator("ticker")
    @classmethod
    def clean_ticker(cls, v: str) -> str:
        return v.strip().upper()


class FalseBreakoutResponse(BaseModel):
    """API Response containing false breakout analysis result details."""
    ticker: str
    false_breakout_probability: int = Field(..., ge=0, le=100, description="False breakout probability scaled 0-100")
    risk_level: str  # LOW | MEDIUM | HIGH | CRITICAL
    warning_signals: List[str] = Field(default_factory=list)
    summary: str
