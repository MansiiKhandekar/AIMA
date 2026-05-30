"""
Market Scanner API Routes.
Exposes endpoints for individual stock analysis and watchlist scanning.
"""
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, status

from app.agents.market_scanner.service import MarketScannerAgent
from app.agents.market_scanner.schemas import (
    StockAnalysisRequest,
    BreakoutAnalysisResponse,
)

router = APIRouter()
scanner_agent = MarketScannerAgent()

# Small realistic default watchlist
DEFAULT_WATCHLIST = ["AAPL", "MSFT", "TSLA", "NVDA", "AMZN", "NFLX", "AMD"]


@router.post(
    "/analyze-stock",
    response_model=BreakoutAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze a single stock ticker for breakouts",
)
async def analyze_stock(request: StockAnalysisRequest) -> BreakoutAnalysisResponse:
    """
    Fetch historical data and compute technical breakout indicators for a single stock.
    """
    try:
        # Analyze ticker using MarketScannerAgent
        candidate = await scanner_agent._analyze_ticker(request.ticker)
        
        if candidate is None:
            return BreakoutAnalysisResponse(
                ticker=request.ticker,
                breakout_detected=False,
                confidence_score=0,
                volume_spike=False,
                momentum_strength="weak",
                summary=f"No breakout detected for {request.ticker}. Price is below resistance level.",
            )
            
        # Translate candidate to response
        confidence_int = int(candidate.raw_confidence * 100)
        volume_spike = candidate.volume_ratio >= 2.0
        
        if candidate.momentum_score >= 0.7:
            momentum_strength = "strong"
        elif candidate.momentum_score >= 0.4:
            momentum_strength = "medium"
        else:
            momentum_strength = "weak"
            
        summary = (
            f"Breakout detected for {candidate.ticker} at {candidate.current_price}. "
            f"Price is {candidate.breakout_pct:.2f}% above resistance level {candidate.resistance_level} "
            f"with a volume ratio of {candidate.volume_ratio:.2f}x."
        )
        
        return BreakoutAnalysisResponse(
            ticker=candidate.ticker,
            breakout_detected=True,
            confidence_score=confidence_int,
            volume_spike=volume_spike,
            momentum_strength=momentum_strength,
            summary=summary,
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze stock {request.ticker}: {str(e)}",
        )


@router.post(
    "/scan-market",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    summary="Scan multiple stocks and return breakout candidates",
)
async def scan_market(tickers: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Analyze multiple stocks (either passed in or the default watchlist) and return breakout candidates.
    """
    scan_tickers = tickers if tickers and len(tickers) > 0 else DEFAULT_WATCHLIST
    
    state = {
        "tickers": scan_tickers,
        "run_id": "manual-scan",
    }
    
    try:
        enriched_state = await scanner_agent.process(state)
        candidates = enriched_state.get("breakout_candidates", [])
        
        return {
            "tickers_scanned": len(scan_tickers),
            "analyzed_tickers": scan_tickers,
            "candidates_found": len(candidates),
            "candidates": candidates,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Market scan failed: {str(e)}",
        )
