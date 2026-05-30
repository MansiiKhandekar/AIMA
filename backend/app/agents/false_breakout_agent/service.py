"""
False Breakout Detection Agent — Service ⭐ CRITICAL AGENT

This is the skeptical layer of AMIA.
It challenges every breakout signal across three weighted dimensions.
"""
from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from app.agents.base_agent import BaseAgent
from app.agents.false_breakout_agent.schemas import (
    FalseBreakoutAnalysisResult,
    FalseBreakoutInput,
)
from app.data.market_data import MarketDataClient

logger = logging.getLogger(__name__)

# ── Pillar Weights ────────────────────────────────────────────────────────────
WEIGHT_VOLUME = 0.40
WEIGHT_VOLATILITY = 0.35
WEIGHT_SENTIMENT = 0.25

# ── Risk Label Thresholds ─────────────────────────────────────────────────────
RISK_THRESHOLDS = {
    "LOW": (0.0, 0.30),
    "MEDIUM": (0.30, 0.55),
    "HIGH": (0.55, 0.75),
    "CRITICAL": (0.75, 1.01),
}


class FalseBreakoutAgent(BaseAgent):
    """
    Agent 3 ⭐: Challenges every breakout signal across three pillars.

    Pillar 1 — Volume Weakness (40%)
        - Lack of volume expansion (ratio below 2.0x)
        - Declining volume on intraday candles
    Pillar 2 — Volatility Instability (35%)
        - Intraday price rejection (long upper wicks, shooting stars)
        - Volatility spike indicating panic or rapid reversal
    Pillar 3 — Sentiment Contradiction (25%)
        - Bullish breakout accompanied by bearish news flow
    """

    name = "FalseBreakoutAgent"

    WEIGHT_VOLUME = WEIGHT_VOLUME
    WEIGHT_VOLATILITY = WEIGHT_VOLATILITY
    WEIGHT_SENTIMENT = WEIGHT_SENTIMENT

    def __init__(self) -> None:
        super().__init__()
        self.data_client = MarketDataClient()

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze false breakout probability for each candidate.

        Reads:  state['breakout_candidates'], state['sentiment_map']
        Writes: state['false_breakout_scores']
        """
        candidates: List[dict] = state.get("breakout_candidates", [])
        sentiment_map: Dict[str, dict] = state.get("sentiment_map", {})
        scores: Dict[str, dict] = {}

        for candidate in candidates:
            try:
                ticker = candidate["ticker"]
                sentiment = sentiment_map.get(ticker, {})

                fb_input = FalseBreakoutInput(
                    ticker=ticker,
                    volume_ratio=candidate.get("volume_ratio", 1.0),
                    momentum_score=candidate.get("momentum_score", 0.5),
                    rsi=candidate.get("rsi"),
                    sentiment_label=sentiment.get("sentiment_label", "NEUTRAL"),
                    bullish_pct=sentiment.get("bullish_pct", 0.5),
                )

                result = await self._analyze(fb_input)
                scores[ticker] = result.model_dump()
            except Exception as e:
                logger.error(f"Error in FalseBreakoutAgent for {candidate.get('ticker')}: {e}", exc_info=True)

        state["false_breakout_scores"] = scores
        return state

    async def _analyze(self, data: FalseBreakoutInput) -> FalseBreakoutAnalysisResult:
        """
        Evaluate technical indicators and sentiment to score false breakout probability.
        """
        # Pillar 1: Volume Weakness
        vol_weakness = self._calculate_volume_weakness(data.volume_ratio)

        # Pillar 2: Volatility / Price Action Instability
        vol_instability, warning_signals = await self._analyze_price_action(data.ticker)

        # Pillar 3: Sentiment Contradiction
        sent_contra = self._calculate_sentiment_contradiction(data.sentiment_label, data.bullish_pct)

        # Compute combined probability
        false_prob = round(
            (self.WEIGHT_VOLUME * vol_weakness)
            + (self.WEIGHT_VOLATILITY * vol_instability)
            + (self.WEIGHT_SENTIMENT * sent_contra),
            4,
        )

        risk_label = self._classify_risk(false_prob)

        # Accumulate risk flags
        flags = self._generate_flags(data, vol_weakness, vol_instability, sent_contra)
        flags.extend(warning_signals)
        # Deduplicate
        flags = list(dict.fromkeys(flags))

        return FalseBreakoutAnalysisResult(
            ticker=data.ticker,
            false_breakout_probability=false_prob,
            risk_label=risk_label,
            volume_weakness_score=round(vol_weakness, 4),
            volatility_instability_score=round(vol_instability, 4),
            sentiment_contradiction_score=round(sent_contra, 4),
            risk_flags=flags,
        )

    def _calculate_volume_weakness(self, volume_ratio: float) -> float:
        """Evaluate volume profile strength; ratios below 2x show lack of participation."""
        vol_weakness = max(0.0, 1.0 - (volume_ratio / 2.0))
        if volume_ratio < 1.2:
            vol_weakness = min(1.0, vol_weakness + 0.2)
        return vol_weakness

    async def _analyze_price_action(self, ticker: str) -> Tuple[float, List[str]]:
        """
        Analyze recent hourly candlesticks for price rejection and erratic volatility.
        """
        signals: List[str] = []
        score = 0.3  # Default neutral score
        
        try:
            df = await self.data_client.get_ohlcv(ticker, period="5d", interval="1h")
            if df is not None and len(df) >= 10:
                df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
                
                last_row = df.iloc[-1]
                close_p = float(last_row["Close"])
                open_p = float(last_row["Open"])
                high_p = float(last_row["High"])
                low_p = float(last_row["Low"])
                
                candle_range = high_p - low_p
                body_size = abs(close_p - open_p)
                
                if candle_range > 0:
                    upper_wick = high_p - max(open_p, close_p)
                    upper_wick_ratio = upper_wick / candle_range
                    
                    # Long upper wick indicates supply/selling pressure
                    if upper_wick_ratio > 0.40:
                        score += 0.25
                        signals.append("Price rejection near high (shooting star signature)")
                    
                    # Small body relative to range indicates indecision
                    if (body_size / candle_range) < 0.12:
                        score += 0.15
                        signals.append("Doji candle detected (breakout indecision)")
                        
                # Close below prior hour indicates immediate reversal pressure
                if len(df) > 1:
                    prev_row = df.iloc[-2]
                    if close_p < float(prev_row["Close"]):
                        score += 0.15
                        signals.append("Price reversing below preceding hour close")

                # Volatility expansion
                closes = df["Close"].astype(float)
                recent_std = float(closes.iloc[-5:].std())
                older_std = float(closes.iloc[-20:].std()) if len(closes) >= 20 else 0.0
                if older_std > 0 and (recent_std / older_std) > 1.5:
                    score += 0.15
                    signals.append("Sudden volatility spike on intraday timeframe")

        except Exception as e:
            logger.warning(f"Error checking price action for {ticker}: {e}")

        return min(max(score, 0.0), 1.0), signals

    def _calculate_sentiment_contradiction(self, sentiment_label: str, bullish_pct: float) -> float:
        """Determines if news/social sentiment matches the bullish price move."""
        if sentiment_label == "BEARISH":
            return 0.85
        elif sentiment_label == "MIXED" or bullish_pct < 0.45:
            return 0.60
        elif sentiment_label == "BULLISH" and bullish_pct > 0.60:
            return 0.15
        return 0.40

    @staticmethod
    def _classify_risk(prob: float) -> str:
        for label, (low, high) in RISK_THRESHOLDS.items():
            if low <= prob < high:
                return label
        return "CRITICAL"

    @staticmethod
    def _generate_flags(
        data: FalseBreakoutInput,
        vol_weakness: float,
        vol_instability: float,
        sent_contra: float,
    ) -> List[str]:
        flags = []
        if vol_weakness > 0.5:
            flags.append("Weak volume confirmation on the breakout")
        if sent_contra > 0.5:
            flags.append("Sentiment dynamics contradict upward momentum")
        if data.rsi and data.rsi > 78:
            flags.append("Extreme overbought conditions (RSI > 78)")
        return flags
