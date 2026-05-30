"""
Sentiment Intelligence Agent — Schemas
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class SentimentInput(BaseModel):
    ticker: str
    run_id: str


class SentimentResult(BaseModel):
    ticker: str
    bullish_pct: float = Field(..., ge=0.0, le=1.0)
    bearish_pct: float = Field(..., ge=0.0, le=1.0)
    neutral_pct: float = Field(..., ge=0.0, le=1.0)
    article_count: int = 0
    reddit_mention_count: int = 0
    top_catalysts: List[str] = []
    sentiment_label: str = "NEUTRAL"  # BULLISH | BEARISH | NEUTRAL | MIXED


class SentimentAgentOutput(BaseModel):
    sentiment_map: dict[str, SentimentResult]
    tickers_analyzed: int
