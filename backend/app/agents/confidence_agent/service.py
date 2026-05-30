"""
Adaptive Confidence Optimization Agent — Service

A lightweight, RL-inspired system that re-weights signal factors
based on historical outcome accuracy.

Design: NOT a full RL system. Uses Exponential Moving Average (EMA)
weight updates on historical signal outcomes. Weights are stored
in the DB, auditable, and versioned.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List

from app.agents.base_agent import BaseAgent
from app.agents.confidence_agent.schemas import (
    OptimizedSignal,
    WeightSet,
    ConfidenceOptimizerOutput,
)

# ── Default Weights (used before any historical data exists) ──────────────────
DEFAULT_WEIGHTS = WeightSet(
    version="v0.1-default",
    volume_weight=0.40,
    momentum_weight=0.25,
    sentiment_weight=0.20,
    false_breakout_weight=0.15,
)


class ConfidenceOptimizerAgent(BaseAgent):
    """
    Agent 4: Re-scores and ranks signals using learned factor weights.

    Scoring formula:
      final_confidence = (
          w_volume    * volume_ratio_normalized +
          w_momentum  * momentum_score +
          w_sentiment * sentiment_score +
          w_fb        * (1 - false_breakout_probability)  # inverted: lower FB = better
      )

    The weights (w_*) are loaded from the DB (latest active ConfidenceWeight row).
    If no historical data exists, DEFAULT_WEIGHTS are used.
    """

    name = "ConfidenceOptimizerAgent"

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Re-score all candidates using learned weights.

        Reads:  state['breakout_candidates'], state['sentiment_map'],
                state['false_breakout_scores']
        Writes: state['optimized_signals']
        """
        candidates: List[dict] = state.get("breakout_candidates", [])
        sentiment_map: Dict[str, dict] = state.get("sentiment_map", {})
        fb_scores: Dict[str, dict] = state.get("false_breakout_scores", {})

        weights = await self._load_active_weights()
        optimized: List[OptimizedSignal] = []

        for candidate in candidates:
            ticker = candidate["ticker"]
            sentiment = sentiment_map.get(ticker, {})
            fb = fb_scores.get(ticker, {})

            signal = self._score_signal(candidate, sentiment, fb, weights)
            optimized.append(signal)

        # ── Rank by final_confidence descending ───────────────────────────────
        optimized.sort(key=lambda s: s.final_confidence, reverse=True)
        for rank, signal in enumerate(optimized, start=1):
            signal.signal_rank = rank

        state["optimized_signals"] = [s.model_dump() for s in optimized]
        return state

    def _score_signal(
        self,
        candidate: dict,
        sentiment: dict,
        fb: dict,
        weights: WeightSet,
    ) -> OptimizedSignal:
        """
        Compute final_confidence from weighted factors.

        TODO (Phase 3): Load weights from DB instead of defaults.
        """
        # Normalize volume ratio to 0–1 (cap at 5x)
        volume_norm = min(candidate.get("volume_ratio", 1.0) / 5.0, 1.0)
        momentum = candidate.get("momentum_score", 0.5)
        # Convert sentiment label to numeric score
        sent_score = {"BULLISH": 0.9, "NEUTRAL": 0.5, "MIXED": 0.4, "BEARISH": 0.1}.get(
            sentiment.get("sentiment_label", "NEUTRAL"), 0.5
        )
        fb_inverted = 1.0 - fb.get("false_breakout_probability", 0.5)

        contributions = {
            "volume": round(weights.volume_weight * volume_norm, 4),
            "momentum": round(weights.momentum_weight * momentum, 4),
            "sentiment": round(weights.sentiment_weight * sent_score, 4),
            "false_breakout_penalty": round(weights.false_breakout_weight * fb_inverted, 4),
        }
        final = round(sum(contributions.values()), 4)

        return OptimizedSignal(
            ticker=candidate["ticker"],
            raw_confidence=candidate.get("raw_confidence", 0.0),
            final_confidence=min(final, 1.0),
            false_breakout_probability=fb.get("false_breakout_probability", 0.5),
            sentiment_label=sentiment.get("sentiment_label", "NEUTRAL"),
            weight_version=weights.version,
            factor_contributions=contributions,
        )

    async def _load_active_weights(self) -> WeightSet:
        """
        TODO (Phase 3): Query DB for the latest active ConfidenceWeight row.
        For now, returns default weights.
        """
        return DEFAULT_WEIGHTS
