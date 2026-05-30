"""
AMIA Database Seeding Script
Populates the SQLite database with realistic mock data for all tables.
"""
import asyncio
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, delete

from app.core.config import settings
from app.core.database import Base
from app.models.watchlist import WatchlistItem
from app.models.pipeline_run import PipelineRun
from app.models.signal import BreakoutSignal
from app.models.sentiment import SentimentResult
from app.models.false_breakout import FalseBreakoutAnalysis
from app.models.reasoning import ReasoningReport
from app.models.outcome import SignalOutcome
from app.models.weight import ConfidenceWeight

# Initialize async engine and session factory
engine = create_async_engine(settings.DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def seed_database():
    print("Connecting to database at:", settings.DATABASE_URL)
    
    # Initialize tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async with AsyncSessionLocal() as db:
        print("Cleaning up existing data...")
        # Clear existing data in reverse order of foreign key relationships
        await db.execute(delete(SignalOutcome))
        await db.execute(delete(ReasoningReport))
        await db.execute(delete(FalseBreakoutAnalysis))
        await db.execute(delete(SentimentResult))
        await db.execute(delete(BreakoutSignal))
        await db.execute(delete(PipelineRun))
        await db.execute(delete(WatchlistItem))
        await db.execute(delete(ConfidenceWeight))
        await db.commit()
        print("Cleaned database tables successfully.")

        # ─── 1. Seed Confidence Weights ─────────────────────────────────────────
        print("Seeding Confidence Weights...")
        weights = [
            ConfidenceWeight(
                version="v1.0.0-initial",
                volume_weight=0.25,
                momentum_weight=0.25,
                sentiment_weight=0.25,
                false_breakout_weight=0.25,
                accuracy_on_fit=0.6250,
                signals_used_for_fit=40,
                is_active=False,
                created_at=datetime.now(timezone.utc) - timedelta(days=15),
                updated_at=datetime.now(timezone.utc) - timedelta(days=15),
            ),
            ConfidenceWeight(
                version="v1.1.0-momentum-boost",
                volume_weight=0.30,
                momentum_weight=0.35,
                sentiment_weight=0.20,
                false_breakout_weight=0.15,
                accuracy_on_fit=0.7420,
                signals_used_for_fit=120,
                is_active=False,
                created_at=datetime.now(timezone.utc) - timedelta(days=7),
                updated_at=datetime.now(timezone.utc) - timedelta(days=7),
            ),
            ConfidenceWeight(
                version="v1.2.0-adaptive-live",
                volume_weight=0.40,
                momentum_weight=0.25,
                sentiment_weight=0.20,
                false_breakout_weight=0.15,
                accuracy_on_fit=0.8145,
                signals_used_for_fit=310,
                is_active=True,
                created_at=datetime.now(timezone.utc) - timedelta(days=1),
                updated_at=datetime.now(timezone.utc) - timedelta(days=1),
            )
        ]
        db.add_all(weights)

        # ─── 2. Seed Watchlist ───────────────────────────────────────────────────
        print("Seeding Watchlist...")
        watchlist_items = [
            WatchlistItem(ticker="AAPL", sector="Technology", is_active=True),
            WatchlistItem(ticker="MSFT", sector="Technology", is_active=True),
            WatchlistItem(ticker="TSLA", sector="Automotive", is_active=True),
            WatchlistItem(ticker="NVDA", sector="Technology", is_active=True),
            WatchlistItem(ticker="AMZN", sector="Consumer Cyclical", is_active=True),
            WatchlistItem(ticker="NFLX", sector="Communication Services", is_active=True),
            WatchlistItem(ticker="AMD", sector="Technology", is_active=True),
            WatchlistItem(ticker="RELIANCE.NS", sector="Conglomerate", is_active=False), # soft-deleted
        ]
        db.add_all(watchlist_items)

        # ─── 3. Seed Pipeline Runs ───────────────────────────────────────────────
        print("Seeding Pipeline Runs...")
        now = datetime.now(timezone.utc)
        
        runs = [
            # 3 days ago
            PipelineRun(
                id=str(uuid.uuid4()),
                status="completed",
                tickers_scanned=7,
                signals_found=2,
                duration_ms=4231.5,
                triggered_at=now - timedelta(days=3),
            ),
            # 2 days ago
            PipelineRun(
                id=str(uuid.uuid4()),
                status="completed",
                tickers_scanned=7,
                signals_found=3,
                duration_ms=3980.2,
                triggered_at=now - timedelta(days=2),
            ),
            # 1 day ago
            PipelineRun(
                id=str(uuid.uuid4()),
                status="completed",
                tickers_scanned=7,
                signals_found=1,
                duration_ms=5112.9,
                triggered_at=now - timedelta(days=1),
            ),
            # Today - Live Run
            PipelineRun(
                id=str(uuid.uuid4()),
                status="completed",
                tickers_scanned=7,
                signals_found=4,
                duration_ms=4592.1,
                triggered_at=now - timedelta(hours=2),
            )
        ]
        db.add_all(runs)
        await db.flush() # ensure run IDs are registered

        # ─── 4. Seed Breakout Signals & Agent Outputs ────────────────────────────
        print("Seeding Breakout Signals...")
        
        # We will create signals corresponding to different runs
        signals_to_create = [
            # Run 0 (3 days ago)
            {
                "run": runs[0],
                "ticker": "AAPL",
                "current_price": 182.50,
                "resistance_level": 180.00,
                "breakout_pct": 1.39,
                "volume_ratio": 2.4,
                "momentum_score": 0.85,
                "rsi": 68.5,
                "raw_confidence": 0.78,
                "final_confidence": 0.81,
                "signal_rank": 1,
                "false_breakout_probability": 0.12,
                "risk_label": "LOW",
                "sentiment_label": "BULLISH",
                "status": "expired",
                "detected_at": now - timedelta(days=3),
                # Sentiment details
                "sentiment": {
                    "bullish_pct": 0.75, "bearish_pct": 0.10, "neutral_pct": 0.15,
                    "article_count": 12, "reddit_mention_count": 85,
                    "top_catalysts": "Strong Q3 earnings report|Strong iPhone demand in Asian markets|Brokerage upgrades to buy label"
                },
                # False breakout details
                "false_breakout": {
                    "false_breakout_probability": 0.12, "risk_label": "LOW",
                    "volume_weakness_score": 0.10, "volatility_instability_score": 0.15, "sentiment_contradiction_score": 0.08,
                    "risk_flags": "none"
                },
                # Reasoning report details
                "reasoning": {
                    "headline": "AAPL confirms clean technical breakout above $180 key resistance",
                    "trust_reasons": "Exceptional volume ratio above 2.4x confirming institutional support|Strong momentum score of 0.85 backed by RSI expansion|Overwhelmingly positive news sentiment following Q3 preview",
                    "caution_reasons": "RSI entering overbought territory near 69|Potential short term profit-taking at $185 psychological resistance",
                    "key_catalysts": "Next week's earnings announcement|Positive supply chain revisions in Taiwan|Tech sector broad index breakout",
                    "risk_summary": "Low probability of a false breakout given high-volume backing and sector tailwinds. Clean technical structure.",
                    "confidence_narrative": "Highly confident technical configuration. The breakout has robust volume validation and strong bullish consensus in media.",
                    "uncertainty_statement": "Uncertainty is limited to macro interest rate comments by the Fed later this week."
                },
                # Outcome
                "outcome": {
                    "price_at_signal": 182.50, "price_24h": 184.20, "price_72h": 186.50, "price_7d": 188.00,
                    "was_correct": True, "actual_move_pct": 3.01
                }
            },
            {
                "run": runs[0],
                "ticker": "TSLA",
                "current_price": 245.20,
                "resistance_level": 242.00,
                "breakout_pct": 1.32,
                "volume_ratio": 1.6,
                "momentum_score": 0.65,
                "rsi": 58.2,
                "raw_confidence": 0.58,
                "final_confidence": 0.52,
                "signal_rank": 2,
                "false_breakout_probability": 0.58,
                "risk_label": "HIGH",
                "sentiment_label": "BEARISH",
                "status": "expired",
                "detected_at": now - timedelta(days=3),
                "sentiment": {
                    "bullish_pct": 0.30, "bearish_pct": 0.55, "neutral_pct": 0.15,
                    "article_count": 22, "reddit_mention_count": 310,
                    "top_catalysts": "NHTSA announces probe into Autopilot system|Reddit negative sentiment due to CEO comments|Supply chain bottlenecks in Shanghai"
                },
                "false_breakout": {
                    "false_breakout_probability": 0.58, "risk_label": "HIGH",
                    "volume_weakness_score": 0.62, "volatility_instability_score": 0.50, "sentiment_contradiction_score": 0.70,
                    "risk_flags": "Diverging volume spike|Contradicting news sentiment|Autopilot regulatory warning"
                },
                "reasoning": {
                    "headline": "TSLA breakout at $242 signals significant false breakout risk",
                    "trust_reasons": "Breakout above multi-week descending resistance line|Short-covering squeeze potential",
                    "caution_reasons": "Volume ratio of 1.6x is weak for a decisive TSLA breakout|Severe sentiment contradiction with regulatory headwinds|RSI shows no structural divergence support",
                    "key_catalysts": "Autopilot investigation results|Delivery numbers update in two weeks",
                    "risk_summary": "High false breakout probability. The move is poorly supported by underlying volume and highly contradicted by negative regulatory sentiment.",
                    "confidence_narrative": "Confidence is downgraded from 0.58 to 0.52 by the Adaptive Optimizer due to regulatory headwinds and sub-par institutional volume.",
                    "uncertainty_statement": "Very high uncertainty. Ticker is highly volatile and susceptible to retail sentiment sweeps."
                },
                "outcome": {
                    "price_at_signal": 245.20, "price_24h": 241.10, "price_72h": 238.50, "price_7d": 236.20,
                    "was_correct": False, "actual_move_pct": -3.67
                }
            },
            
            # Run 3 (Today - Live Run)
            {
                "run": runs[3],
                "ticker": "NVDA",
                "current_price": 955.00,
                "resistance_level": 940.00,
                "breakout_pct": 1.60,
                "volume_ratio": 3.1,
                "momentum_score": 0.94,
                "rsi": 74.8,
                "raw_confidence": 0.91,
                "final_confidence": 0.94,
                "signal_rank": 1,
                "false_breakout_probability": 0.05,
                "risk_label": "LOW",
                "sentiment_label": "BULLISH",
                "status": "active",
                "detected_at": now - timedelta(hours=2),
                "sentiment": {
                    "bullish_pct": 0.88, "bearish_pct": 0.02, "neutral_pct": 0.10,
                    "article_count": 35, "reddit_mention_count": 642,
                    "top_catalysts": "Massive demand for Blackwell chips confirmed by supply chain|AI cloud capital expenditure budgets increased by tech giants|HSBC raises target price to $1100"
                },
                "false_breakout": {
                    "false_breakout_probability": 0.05, "risk_label": "LOW",
                    "volume_weakness_score": 0.03, "volatility_instability_score": 0.08, "sentiment_contradiction_score": 0.02,
                    "risk_flags": "none"
                },
                "reasoning": {
                    "headline": "NVDA surging above $940 all-time-high on explosive Blackwell chip metrics",
                    "trust_reasons": "Massive institutional buying volume at 3.1x average|Explosive momentum score of 0.94 indicating standard trend extension|Unprecedented AI hyperscaler capex growth commitments",
                    "caution_reasons": "RSI at 74.8 represents technical overbought status|Valuation multiple stretching",
                    "key_catalysts": "Major tech keynote on Wednesday|Next tier AI startup funding rounds",
                    "risk_summary": "Almost zero risk of false breakout. Every fundamental and technical metric is aligned for a continuation run.",
                    "confidence_narrative": "Highly confident breakout setup. The system upgrades the final confidence score to 0.94 based on extreme high-volume institutional demand and strong structural catalyst backing.",
                    "uncertainty_statement": "Minimal near-term technical uncertainty."
                },
                "outcome": None
            },
            {
                "run": runs[3],
                "ticker": "MSFT",
                "current_price": 425.40,
                "resistance_level": 420.00,
                "breakout_pct": 1.28,
                "volume_ratio": 2.1,
                "momentum_score": 0.81,
                "rsi": 63.4,
                "raw_confidence": 0.76,
                "final_confidence": 0.78,
                "signal_rank": 2,
                "false_breakout_probability": 0.18,
                "risk_label": "LOW",
                "sentiment_label": "BULLISH",
                "status": "active",
                "detected_at": now - timedelta(hours=2),
                "sentiment": {
                    "bullish_pct": 0.68, "bearish_pct": 0.07, "neutral_pct": 0.25,
                    "article_count": 18, "reddit_mention_count": 112,
                    "top_catalysts": "Copilot integration showing high corporate subscription growth|Azure cloud market share gains|New developer features in VS Code"
                },
                "false_breakout": {
                    "false_breakout_probability": 0.18, "risk_label": "LOW",
                    "volume_weakness_score": 0.12, "volatility_instability_score": 0.20, "sentiment_contradiction_score": 0.15,
                    "risk_flags": "none"
                },
                "reasoning": {
                    "headline": "MSFT breaks above $420 resistance backed by solid Azure and Copilot momentum",
                    "trust_reasons": "Breakout is backed by strong 2.1x average volume|Healthy RSI showing room for upward movement before overbought territory|Excellent corporate sentiment surveys",
                    "caution_reasons": "Overall stock market index trading near resistance|Potential profit taking ahead of macroeconomic data release",
                    "key_catalysts": "Azure quarterly results|Upcoming AI product announcements",
                    "risk_summary": "Low false breakout probability. Technically and fundamentally a highly stable corporate breakout.",
                    "confidence_narrative": "Solid, robust tech setup. The optimizer yields a high confidence rank of 0.78 based on reliable technical factors.",
                    "uncertainty_statement": "Very low uncertainty."
                },
                "outcome": None
            },
            {
                "run": runs[3],
                "ticker": "NFLX",
                "current_price": 612.00,
                "resistance_level": 605.00,
                "breakout_pct": 1.15,
                "volume_ratio": 1.3,
                "momentum_score": 0.58,
                "rsi": 54.5,
                "raw_confidence": 0.59,
                "final_confidence": 0.54,
                "signal_rank": 3,
                "false_breakout_probability": 0.44,
                "risk_label": "MEDIUM",
                "sentiment_label": "MIXED",
                "status": "active",
                "detected_at": now - timedelta(hours=2),
                "sentiment": {
                    "bullish_pct": 0.45, "bearish_pct": 0.35, "neutral_pct": 0.20,
                    "article_count": 14, "reddit_mention_count": 48,
                    "top_catalysts": "Password sharing crackdown yields net subscriber growth|Growing competition from local streaming rivals|Price increases in European subscription tiers"
                },
                "false_breakout": {
                    "false_breakout_probability": 0.44, "risk_label": "MEDIUM",
                    "volume_weakness_score": 0.50, "volatility_instability_score": 0.38, "sentiment_contradiction_score": 0.40,
                    "risk_flags": "Sub-average breakout volume|Mixed user reaction to price increases"
                },
                "reasoning": {
                    "headline": "NFLX pushes above $605, but thin trading volume raises caution",
                    "trust_reasons": "Consolidation pattern breakout spanning three weeks|Net subscriber additions trend remains solid",
                    "caution_reasons": "Extremely weak volume ratio of 1.3x indicating low institutional commitment|Mixed public reaction regarding new price changes|Stretched technical indicators",
                    "key_catalysts": "Upcoming quarterly subscriber earnings report|New content release slate",
                    "risk_summary": "Medium risk of false breakout. Caution is advised due to weak volume backing and mixed sentiment drivers.",
                    "confidence_narrative": "Optimizer downgrades NFLX breakout from 0.59 to 0.54 due to low volume validation and average momentum strength.",
                    "uncertainty_statement": "Moderately high uncertainty. Price may consolidate back below resistance."
                },
                "outcome": None
            },
            {
                "run": runs[3],
                "ticker": "AMD",
                "current_price": 168.90,
                "resistance_level": 168.00,
                "breakout_pct": 0.53,
                "volume_ratio": 1.1,
                "momentum_score": 0.48,
                "rsi": 51.2,
                "raw_confidence": 0.54,
                "final_confidence": 0.45,
                "signal_rank": 4,
                "false_breakout_probability": 0.72,
                "risk_label": "CRITICAL",
                "sentiment_label": "NEUTRAL",
                "status": "invalidated",
                "detected_at": now - timedelta(hours=2),
                "sentiment": {
                    "bullish_pct": 0.35, "bearish_pct": 0.30, "neutral_pct": 0.35,
                    "article_count": 8, "reddit_mention_count": 52,
                    "top_catalysts": "Rival chip maker launches competitive product lines|Brokerage maintains hold rating|Supply chain forecast remains flat"
                },
                "false_breakout": {
                    "false_breakout_probability": 0.72, "risk_label": "CRITICAL",
                    "volume_weakness_score": 0.75, "volatility_instability_score": 0.65, "sentiment_contradiction_score": 0.55,
                    "risk_flags": "Immediate resistance rejection|Severe volume weakness|Lack of clear fundamental catalyst|Rival GPU price cuts"
                },
                "reasoning": {
                    "headline": "AMD breakout at $168 hits immediate rejection; major bull-trap warning",
                    "trust_reasons": "Intraday high crossed above key horizontal level",
                    "caution_reasons": "Breakout has completely failed to hold with only 1.1x volume ratio|Critical false breakout probability of 72% calculated by sub-agents|Rival products compressing margins",
                    "key_catalysts": "Annual developer conference|Server processor sales update",
                    "risk_summary": "Critical false breakout risk. The breakout has already been rejected, validating the agent's risk warning.",
                    "confidence_narrative": "Optimizer aggressively reduces confidence score to 0.45, triggering an invalidation alert.",
                    "uncertainty_statement": "Highly unstable. Avoid entry until clean volume validation emerges."
                },
                "outcome": None
            }
        ]

        print("Persisting signals and detailed agent records to SQLite...")
        for sig_def in signals_to_create:
            # Create BreakoutSignal
            signal = BreakoutSignal(
                id=str(uuid.uuid4()),
                run_id=sig_def["run"].id,
                ticker=sig_def["ticker"],
                current_price=sig_def["current_price"],
                resistance_level=sig_def["resistance_level"],
                breakout_pct=sig_def["breakout_pct"],
                volume_ratio=sig_def["volume_ratio"],
                momentum_score=sig_def["momentum_score"],
                rsi=sig_def["rsi"],
                raw_confidence=sig_def["raw_confidence"],
                final_confidence=sig_def["final_confidence"],
                signal_rank=sig_def["signal_rank"],
                false_breakout_probability=sig_def["false_breakout_probability"],
                risk_label=sig_def["risk_label"],
                sentiment_label=sig_def["sentiment_label"],
                status=sig_def["status"],
                detected_at=sig_def["detected_at"],
            )
            db.add(signal)
            await db.flush() # get signal ID for foreign keys
            
            # Create SentimentResult
            sent = sig_def["sentiment"]
            db.add(SentimentResult(
                id=str(uuid.uuid4()),
                signal_id=signal.id,
                ticker=signal.ticker,
                bullish_pct=sent["bullish_pct"],
                bearish_pct=sent["bearish_pct"],
                neutral_pct=sent["neutral_pct"],
                article_count=sent["article_count"],
                reddit_mention_count=sent["reddit_mention_count"],
                top_catalysts=sent["top_catalysts"],
                sentiment_label=signal.sentiment_label,
            ))
            
            # Create FalseBreakoutAnalysis
            fb = sig_def["false_breakout"]
            db.add(FalseBreakoutAnalysis(
                id=str(uuid.uuid4()),
                signal_id=signal.id,
                ticker=signal.ticker,
                false_breakout_probability=fb["false_breakout_probability"],
                risk_label=fb["risk_label"],
                volume_weakness_score=fb["volume_weakness_score"],
                volatility_instability_score=fb["volatility_instability_score"],
                sentiment_contradiction_score=fb["sentiment_contradiction_score"],
                risk_flags=fb["risk_flags"],
            ))
            
            # Create ReasoningReport
            reas = sig_def["reasoning"]
            db.add(ReasoningReport(
                id=str(uuid.uuid4()),
                signal_id=signal.id,
                ticker=signal.ticker,
                headline=reas["headline"],
                trust_reasons=reas["trust_reasons"],
                caution_reasons=reas["caution_reasons"],
                key_catalysts=reas["key_catalysts"],
                risk_summary=reas["risk_summary"],
                confidence_narrative=reas["confidence_narrative"],
                uncertainty_statement=reas["uncertainty_statement"],
                model_used="gpt-4o-mini",
            ))
            
            # Create SignalOutcome if applicable
            out = sig_def["outcome"]
            if out:
                db.add(SignalOutcome(
                    id=str(uuid.uuid4()),
                    signal_id=signal.id,
                    ticker=signal.ticker,
                    price_at_signal=out["price_at_signal"],
                    price_24h=out["price_24h"],
                    price_72h=out["price_72h"],
                    price_7d=out["price_7d"],
                    was_correct=out["was_correct"],
                    actual_move_pct=out["actual_move_pct"],
                ))
                
        await db.commit()
        print("Database seeded successfully with institutional-grade breakout intelligence!")

if __name__ == '__main__':
    asyncio.run(seed_database())
