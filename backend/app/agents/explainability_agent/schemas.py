"""
Explainability Agent — Schemas
"""
from typing import List, Optional
from pydantic import BaseModel


class ExplainabilityInput(BaseModel):
    ticker: str
    final_confidence: float
    false_breakout_probability: float
    risk_label: str
    sentiment_label: str
    risk_flags: List[str] = []
    trust_factors: dict = {}   # factor_contributions from optimizer
    top_catalysts: List[str] = []
    rsi: Optional[float] = None
    volume_ratio: float = 1.0


class ReasoningReport(BaseModel):
    ticker: str
    headline: str
    trust_reasons: List[str]
    caution_reasons: List[str]
    key_catalysts: List[str]
    risk_summary: str
    confidence_narrative: str
    uncertainty_statement: str
    model_used: str = "template"


class ExplainabilityOutput(BaseModel):
    reasoning_reports: dict[str, ReasoningReport]
    reports_generated: int
