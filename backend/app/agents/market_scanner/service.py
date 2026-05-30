"""
Market Scanner Agent — Service
Fetches stock data and runs technical indicators to detect breakout candidates.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from app.agents.base_agent import BaseAgent
from app.agents.market_scanner.schemas import (
    BreakoutCandidate,
    MarketScannerOutput,
)
from app.agents.market_scanner.indicators import (
    calculate_moving_average,
    calculate_rsi,
    detect_volume_spike,
    detect_breakout_levels,
)
from app.data.market_data import MarketDataClient

logger = logging.getLogger(__name__)


class MarketScannerAgent(BaseAgent):
    """
    Agent 1: Scans the watchlist for breakout candidates.
    
    Responsibilities:
    - Fetch OHLCV data via MarketDataClient
    - Compute technical indicators (RSI, MA, resistance/support, volume ratio)
    - Calculate a multi-factor breakout confidence score
    - Filter and output candidates with high breakout probability
    """

    name = "MarketScannerAgent"
    MIN_BREAKOUT_CONFIDENCE = 0.50

    def __init__(self) -> None:
        super().__init__()
        self.data_client = MarketDataClient()

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Scan tickers and populate state['breakout_candidates'].

        Args:
            state: Must contain 'tickers' (List[str]) and 'run_id' (str)

        Returns:
            state enriched with 'breakout_candidates'
        """
        tickers: List[str] = state.get("tickers", [])
        run_id: str = state.get("run_id", "")

        candidates: List[BreakoutCandidate] = []

        for ticker in tickers:
            try:
                candidate = await self._analyze_ticker(ticker)
                if candidate is not None:
                    candidates.append(candidate)
            except Exception as e:
                logger.error(f"Error scanning ticker {ticker}: {e}", exc_info=True)

        output = MarketScannerOutput(
            run_id=run_id,
            candidates=candidates,
            tickers_scanned=len(tickers),
            candidates_found=len(candidates),
        )

        state["breakout_candidates"] = [c.model_dump() for c in candidates]
        state["tickers_scanned"] = len(tickers)
        return state

    async def _analyze_ticker(self, ticker: str) -> Optional[BreakoutCandidate]:
        """
        Analyze a single ticker for breakout conditions.

        Args:
            ticker: Stock symbol (e.g. 'AAPL')

        Returns:
            BreakoutCandidate if a valid breakout is detected, otherwise None.
        """
        # Fetch 60-day daily OHLCV data
        df = await self.data_client.get_ohlcv(ticker, period="3mo", interval="1d")
        if df is None or len(df) < 30:
            logger.warning(f"Insufficient data to analyze {ticker}")
            return None

        # Clean/align columns (in case yfinance returns MultiIndex or lowercase columns)
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        
        # Ensure we have required columns
        required_cols = {"Open", "High", "Low", "Close", "Volume"}
        if not required_cols.issubset(df.columns):
            logger.error(f"Missing required columns in data for {ticker}: {df.columns}")
            return None

        # Convert to Series for indicators
        close_series = df["Close"].astype(float)
        high_series = df["High"].astype(float)
        low_series = df["Low"].astype(float)
        volume_series = df["Volume"].astype(float)

        current_price = float(close_series.iloc[-1])

        # Compute Technical Indicators
        # 1. Moving Averages
        sma20 = calculate_moving_average(close_series, window=20, ma_type="SMA")
        sma50 = calculate_moving_average(close_series, window=50, ma_type="SMA")
        
        # 2. RSI (14)
        rsi_series = calculate_rsi(close_series, window=14)
        current_rsi = float(rsi_series.iloc[-1])

        # 3. Volume spike ratio
        volume_ratio_series = detect_volume_spike(volume_series, window=20)
        current_volume_ratio = float(volume_ratio_series.iloc[-1])

        # 4. Breakout Levels (Resistance / Support)
        levels = detect_breakout_levels(high_series, low_series, window=20)
        resistance = float(levels["resistance"].iloc[-1])
        
        if np.isnan(resistance) or resistance <= 0:
            return None

        # Breakout calculation
        is_breakout = current_price > resistance
        breakout_pct = ((current_price - resistance) / resistance) * 100.0

        if not is_breakout:
            return None

        # Calculate Confidence Score
        raw_confidence, momentum_score = self._calculate_confidence(
            current_price=current_price,
            resistance=resistance,
            volume_ratio=current_volume_ratio,
            rsi=current_rsi,
            sma20=float(sma20.iloc[-1]) if not sma20.empty else None,
            sma50=float(sma50.iloc[-1]) if not sma50.empty else None,
            close_series=close_series
        )

        if raw_confidence < self.MIN_BREAKOUT_CONFIDENCE:
            return None

        return BreakoutCandidate(
            ticker=ticker,
            current_price=round(current_price, 4),
            resistance_level=round(resistance, 4),
            breakout_pct=round(breakout_pct, 4),
            volume_ratio=round(current_volume_ratio, 4),
            momentum_score=round(momentum_score, 4),
            rsi=round(current_rsi, 2) if not np.isnan(current_rsi) else None,
            raw_confidence=round(raw_confidence, 4),
            detected_at=datetime.now(timezone.utc),
        )

    def _calculate_confidence(
        self,
        current_price: float,
        resistance: float,
        volume_ratio: float,
        rsi: float,
        sma20: Optional[float],
        sma50: Optional[float],
        close_series: pd.Series
    ) -> Tuple[float, float]:
        """
        Calculate breakout confidence and momentum scores based on multiple factors.
        """
        score = 0.0
        
        # Factor 1: Price Breakout Strength (max +0.30)
        breakout_pct = (current_price - resistance) / resistance
        if breakout_pct > 0.05:  # Over 5% above resistance
            score += 0.30
        elif breakout_pct > 0.02:  # 2% to 5% above resistance
            score += 0.25
        else:  # Under 2% above resistance
            score += 0.15

        # Factor 2: Volume Confirmation (max +0.30)
        if volume_ratio >= 2.0:
            score += 0.30
        elif volume_ratio >= 1.5:
            score += 0.20
        elif volume_ratio >= 1.0:
            score += 0.10

        # Factor 3: Momentum / Trend Alignment (max +0.25)
        if sma20 and sma50:
            if current_price > sma20 and sma20 > sma50:
                score += 0.15
            elif current_price > sma20:
                score += 0.05

        # RSI score contribution
        if 50.0 <= rsi <= 70.0:
            score += 0.10
        elif rsi > 70.0:  # Strong trend, but watch for overbought
            score += 0.05

        # Normalize RSI to 0-1 momentum score
        momentum_score = min(max((rsi - 30.0) / 40.0, 0.0), 1.0)

        # Factor 4: Volatility Expansion (max +0.15)
        recent_std = float(close_series.iloc[-5:].std())
        older_std = float(close_series.iloc[-20:].std())
        if older_std > 0 and (recent_std / older_std) > 1.2:
            score += 0.15
        elif older_std > 0:
            score += 0.05

        return min(max(score, 0.0), 1.0), momentum_score
