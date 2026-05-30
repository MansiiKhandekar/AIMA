"""
Adaptive Confidence Optimization Agent — Schemas
"""
from typing import Dict, Optional
from pydantic import BaseModel, Field


class WeightSet(BaseModel):
    """The active factor weights used for scoring."""
    version: str
    volume_weight: float = Field(default=0.40, ge=0.0, le=1.0)
    momentum_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    sentiment_weight: float = Field(default=0.20, ge=0.0, le=1.0)
    false_breakout_weight: float = Field(default=0.15, ge=0.0, le=1.0)


class OptimizedSignal(BaseModel):
    ticker: str
    raw_confidence: float
    final_confidence: float = Field(..., ge=0.0, le=1.0)
    false_breakout_probability: float
    sentiment_label: str
    weight_version: str
    factor_contributions: Dict[str, float]  # factor -> contribution to final score
    signal_rank: Optional[int] = None


class ConfidenceOptimizerOutput(BaseModel):
    optimized_signals: list[OptimizedSignal]
    weight_version_used: str
    signals_ranked: int
