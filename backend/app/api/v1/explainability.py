"""
Explainability Agent API Routes.
Exposes endpoints for generating human-readable reasoning reports.
"""
from typing import List
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from app.agents.explainability_agent.service import ExplainabilityAgent

router = APIRouter()
explainability_agent = ExplainabilityAgent()


class ExplainabilityRequest(BaseModel):
    """API Request to generate reasoning report for a ticker."""
    ticker: str = Field(..., description="Stock symbol (e.g. AAPL, RELIANCE.NS)")
    breakout_detected: bool = Field(True, description="Whether a breakout has been detected")
    breakout_confidence_score: int = Field(..., ge=0, le=100, description="Breakout confidence score (0-100)")
    false_breakout_probability: int = Field(..., ge=0, le=100, description="False breakout probability (0-100)")
    momentum_strength: str = Field(..., description="Momentum strength (strong, medium, weak)")
    warning_signals: List[str] = Field(default_factory=list, description="List of warning signals")

    @field_validator("ticker")
    @classmethod
    def clean_ticker(cls, v: str) -> str:
        return v.strip().upper()


class ExplainabilityResponse(BaseModel):
    """API Response containing the structured market reasoning report."""
    ticker: str
    market_summary: str
    confidence_interpretation: str
    risk_assessment: str
    overall_signal_quality: str


@router.post(
    "/generate-report",
    response_model=ExplainabilityResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate institutional-style reasoning report for a breakout signal",
)
async def generate_report(request: ExplainabilityRequest) -> ExplainabilityResponse:
    """
    Combines breakout checks, false breakout probabilities, and warning signals
    to output structured human-readable explainability.
    """
    try:
        # Convert integer scores (0-100) back to float representation (0.0 to 1.0)
        # expected by the agent's internal generate_reasoning logic.
        report_dict = explainability_agent.generate_reasoning(
            ticker=request.ticker,
            breakout_confidence=float(request.breakout_confidence_score / 100.0),
            breakout_detected=request.breakout_detected,
            false_breakout_prob=float(request.false_breakout_probability / 100.0),
            momentum_strength=request.momentum_strength.lower(),
            warning_signals=request.warning_signals,
        )

        return ExplainabilityResponse(
            ticker=report_dict["ticker"],
            market_summary=report_dict["market_summary"],
            confidence_interpretation=report_dict["confidence_interpretation"],
            risk_assessment=report_dict["risk_assessment"],
            overall_signal_quality=report_dict["overall_signal_quality"],
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate reasoning report: {str(e)}",
        )
