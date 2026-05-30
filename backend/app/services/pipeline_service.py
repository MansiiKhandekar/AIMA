"""
Pipeline Service — orchestrates pipeline runs and persists results to DB.
"""
import time
from datetime import datetime, timezone
from typing import Any, Dict, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.pipeline_run import PipelineRun
from app.models.signal import BreakoutSignal
from app.models.sentiment import SentimentResult
from app.models.false_breakout import FalseBreakoutAnalysis
from app.models.reasoning import ReasoningReport
from app.orchestration.pipeline import run_pipeline


class PipelineService:
    """
    Manages end-to-end pipeline execution:
    1. Load watchlist from DB
    2. Execute LangGraph pipeline
    3. Persist all agent outputs to DB
    4. Return summary
    """

    async def run_pipeline(self) -> Dict[str, Any]:
        """Execute the full pipeline and persist results."""
        async with AsyncSessionLocal() as db:
            # ── Load active watchlist ─────────────────────────────────────────
            tickers = await self._load_watchlist(db)
            if not tickers:
                return {"message": "Watchlist is empty", "signals_found": 0}

            # ── Create pipeline run record ────────────────────────────────────
            run = PipelineRun(
                status="running",
                triggered_at=datetime.now(timezone.utc),
                tickers_scanned=len(tickers),
            )
            db.add(run)
            await db.flush()  # get the run.id

            # ── Execute LangGraph pipeline ────────────────────────────────────
            start = time.monotonic()
            try:
                state = await run_pipeline(tickers)
                duration_ms = (time.monotonic() - start) * 1000

                # ── Persist agent outputs ─────────────────────────────────────
                signals_saved = await self._persist_signals(db, run.id, state)

                # ── Mark run complete ─────────────────────────────────────────
                run.status = "completed"
                run.signals_found = signals_saved
                run.duration_ms = duration_ms

                await db.commit()
                return {
                    "run_id": run.id,
                    "status": "completed",
                    "tickers_scanned": len(tickers),
                    "signals_found": signals_saved,
                    "duration_ms": round(duration_ms, 2),
                }

            except Exception as e:
                run.status = "failed"
                run.error_message = str(e)
                await db.commit()
                raise

    async def _load_watchlist(self, db: AsyncSession) -> List[str]:
        """Fetch active tickers from the watchlist table."""
        from app.models.watchlist import WatchlistItem
        result = await db.execute(
            select(WatchlistItem.ticker).where(WatchlistItem.is_active == True)
        )
        return [row[0] for row in result.fetchall()]

    async def _persist_signals(
        self, db: AsyncSession, run_id: str, state: dict
    ) -> int:
        """Write all optimized signals and their nested agent outputs to DB."""
        optimized: List[dict] = state.get("optimized_signals", [])
        sentiment_map: Dict[str, dict] = state.get("sentiment_map", {})
        fb_scores: Dict[str, dict] = state.get("false_breakout_scores", {})
        reasoning_reports: Dict[str, dict] = state.get("reasoning_reports", {})
        # Map ticker → raw candidate for price/volume fields
        candidates_map: Dict[str, dict] = {
            c["ticker"]: c for c in state.get("breakout_candidates", [])
        }

        count = 0
        for signal_data in optimized:
            ticker = signal_data["ticker"]
            candidate = candidates_map.get(ticker, {})

            # ── Create BreakoutSignal ─────────────────────────────────────────
            signal = BreakoutSignal(
                run_id=run_id,
                ticker=ticker,
                current_price=candidate.get("current_price", 0.0),
                resistance_level=candidate.get("resistance_level", 0.0),
                breakout_pct=candidate.get("breakout_pct", 0.0),
                volume_ratio=candidate.get("volume_ratio", 1.0),
                momentum_score=candidate.get("momentum_score", 0.5),
                rsi=candidate.get("rsi"),
                raw_confidence=signal_data.get("raw_confidence", 0.0),
                final_confidence=signal_data.get("final_confidence", 0.0),
                signal_rank=signal_data.get("signal_rank"),
                false_breakout_probability=signal_data.get("false_breakout_probability", 0.5),
                risk_label=fb_scores.get(ticker, {}).get("risk_label", "UNKNOWN"),
                sentiment_label=signal_data.get("sentiment_label", "NEUTRAL"),
                detected_at=datetime.now(timezone.utc),
            )
            db.add(signal)
            await db.flush()  # get signal.id for FK relations

            # ── Sentiment ─────────────────────────────────────────────────────
            if ticker in sentiment_map:
                s = sentiment_map[ticker]
                catalysts = "|".join(s.get("top_catalysts", []))
                db.add(SentimentResult(
                    signal_id=signal.id,
                    ticker=ticker,
                    bullish_pct=s.get("bullish_pct", 0.5),
                    bearish_pct=s.get("bearish_pct", 0.25),
                    neutral_pct=s.get("neutral_pct", 0.25),
                    article_count=s.get("article_count", 0),
                    reddit_mention_count=s.get("reddit_mention_count", 0),
                    top_catalysts=catalysts or None,
                    sentiment_label=s.get("sentiment_label", "NEUTRAL"),
                ))

            # ── False Breakout ────────────────────────────────────────────────
            if ticker in fb_scores:
                fb = fb_scores[ticker]
                flags = "|".join(fb.get("risk_flags", []))
                db.add(FalseBreakoutAnalysis(
                    signal_id=signal.id,
                    ticker=ticker,
                    false_breakout_probability=fb.get("false_breakout_probability", 0.5),
                    risk_label=fb.get("risk_label", "MEDIUM"),
                    volume_weakness_score=fb.get("volume_weakness_score", 0.0),
                    volatility_instability_score=fb.get("volatility_instability_score", 0.0),
                    sentiment_contradiction_score=fb.get("sentiment_contradiction_score", 0.0),
                    risk_flags=flags or None,
                ))

            # ── Reasoning Report ──────────────────────────────────────────────
            if ticker in reasoning_reports:
                r = reasoning_reports[ticker]
                db.add(ReasoningReport(
                    signal_id=signal.id,
                    ticker=ticker,
                    headline=r.get("headline", ""),
                    trust_reasons="|".join(r.get("trust_reasons", [])) or None,
                    caution_reasons="|".join(r.get("caution_reasons", [])) or None,
                    key_catalysts="|".join(r.get("key_catalysts", [])) or None,
                    risk_summary=r.get("risk_summary"),
                    confidence_narrative=r.get("confidence_narrative"),
                    uncertainty_statement=r.get("uncertainty_statement"),
                    model_used=r.get("model_used", "template"),
                ))

            count += 1

        return count
