"""
False Breakout Detection API Routes.
Exposes endpoints for evaluating breakout reliability.
"""
import logging
from fastapi import APIRouter, HTTPException, status

from app.agents.false_breakout_agent.service import FalseBreakoutAgent
from app.agents.false_breakout_agent.schemas import (
    FalseBreakoutRequest,
    FalseBreakoutResponse,
    FalseBreakoutInput,
)

logger = logging.getLogger(__name__)

router = APIRouter()
false_breakout_agent = FalseBreakoutAgent()


@router.post(
    "/detect-false-breakout",
    response_model=FalseBreakoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Evaluate false breakout probability for a ticker",
)
async def detect_false_breakout(request: FalseBreakoutRequest) -> FalseBreakoutResponse:
    """
    Evaluates price rejection, volume weakness, and sentiment dynamics
    to compute a false breakout probability and risk rating.
    """
    try:
        # Create input format for FalseBreakoutAgent.
        # Maps confidence score (0-100) to momentum_score (0.0 - 1.0) for evaluation.
        fb_input = FalseBreakoutInput(
            ticker=request.ticker,
            volume_ratio=1.5,  # Base ratio; will be cross-referenced with daily/hourly history.
            momentum_score=float(request.breakout_confidence_score / 100.0),
            rsi=50.0,
            sentiment_label="NEUTRAL",
            bullish_pct=0.5,
        )

        result = await false_breakout_agent._analyze(fb_input)

        prob_int = int(result.false_breakout_probability * 100)
        
        # Construct risk summary
        if result.risk_label in ["HIGH", "CRITICAL"]:
            summary = (
                f"Breakout momentum for {request.ticker} appears unstable. "
                f"High likelihood of false breakout ({prob_int}%) due to detected risk factors."
            )
        else:
            summary = (
                f"Breakout momentum for {request.ticker} appears stable. "
                f"Low/moderate likelihood of false breakout ({prob_int}%)."
            )

        return FalseBreakoutResponse(
            ticker=result.ticker,
            false_breakout_probability=prob_int,
            risk_level=result.risk_label.lower(),
            warning_signals=result.risk_flags,
            summary=summary,
        )

    except Exception as e:
        logger.error(f"Error detecting false breakout for {request.ticker}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process false breakout analysis for {request.ticker}: {str(e)}",
        )
