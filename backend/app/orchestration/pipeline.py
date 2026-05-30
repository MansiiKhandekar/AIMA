"""
LangGraph Pipeline Orchestration
Defines the StateGraph that flows through all 5 agents.
"""
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, TypedDict

from langgraph.graph import StateGraph, END

from app.agents.market_scanner import MarketScannerAgent
from app.agents.sentiment_agent import SentimentAgent
from app.agents.false_breakout_agent import FalseBreakoutAgent
from app.agents.confidence_agent import ConfidenceOptimizerAgent
from app.agents.explainability_agent import ExplainabilityAgent


# ── Shared Pipeline State ─────────────────────────────────────────────────────

class PipelineState(TypedDict, total=False):
    """The single state object that flows through the entire LangGraph pipeline."""
    run_id: str
    triggered_at: str
    tickers: List[str]

    # Agent outputs (populated as the graph executes)
    breakout_candidates: List[Dict]
    sentiment_map: Dict[str, Dict]
    false_breakout_scores: Dict[str, Dict]
    optimized_signals: List[Dict]
    reasoning_reports: Dict[str, Dict]

    # Metadata
    tickers_scanned: int
    errors: List[Dict]
    timing: Dict[str, float]


# ── Singleton Agent Instances ─────────────────────────────────────────────────
_scanner = MarketScannerAgent()
_sentiment = SentimentAgent()
_false_breakout = FalseBreakoutAgent()
_confidence = ConfidenceOptimizerAgent()
_explainability = ExplainabilityAgent()


# ── Graph Node Wrappers ────────────────────────────────────────────────────────

async def node_market_scanner(state: PipelineState) -> PipelineState:
    return await _scanner.run(state)


async def node_sentiment(state: PipelineState) -> PipelineState:
    return await _sentiment.run(state)


async def node_false_breakout(state: PipelineState) -> PipelineState:
    return await _false_breakout.run(state)


async def node_confidence(state: PipelineState) -> PipelineState:
    return await _confidence.run(state)


async def node_explainability(state: PipelineState) -> PipelineState:
    return await _explainability.run(state)


def has_candidates(state: PipelineState) -> str:
    """Conditional edge: skip downstream agents if no candidates found."""
    candidates = state.get("breakout_candidates", [])
    return "continue" if candidates else "skip"


# ── Build the Graph ───────────────────────────────────────────────────────────

def build_pipeline() -> Any:
    """
    Construct the LangGraph StateGraph for the AMIA pipeline.

    Flow:
      market_scanner
          ↓ (if candidates found)
      sentiment ──┐
                  ├── both run, false_breakout reads both outputs
      false_breakout ◄─┘
          ↓
      confidence_optimizer
          ↓
      explainability
          ↓
         END

    Note: In LangGraph, true parallel execution of sentiment + false_breakout
    requires LangGraph's fan-out syntax. For Phase 1, they run sequentially
    (sentiment first, then false_breakout reads its output). Parallel
    execution can be added in Phase 2 for performance.
    """
    graph = StateGraph(PipelineState)

    # ── Add nodes ─────────────────────────────────────────────────────────────
    graph.add_node("market_scanner", node_market_scanner)
    graph.add_node("sentiment", node_sentiment)
    graph.add_node("false_breakout", node_false_breakout)
    graph.add_node("confidence", node_confidence)
    graph.add_node("explainability", node_explainability)

    # ── Set entry point ───────────────────────────────────────────────────────
    graph.set_entry_point("market_scanner")

    # ── Conditional routing after scanner ────────────────────────────────────
    graph.add_conditional_edges(
        "market_scanner",
        has_candidates,
        {"continue": "sentiment", "skip": END},
    )

    # ── Linear flow ───────────────────────────────────────────────────────────
    graph.add_edge("sentiment", "false_breakout")
    graph.add_edge("false_breakout", "confidence")
    graph.add_edge("confidence", "explainability")
    graph.add_edge("explainability", END)

    return graph.compile()


# ── Compiled pipeline (singleton) ────────────────────────────────────────────
pipeline = build_pipeline()


async def run_pipeline(tickers: List[str]) -> PipelineState:
    """Execute the full AMIA pipeline for a list of tickers."""
    initial_state: PipelineState = {
        "run_id": str(uuid.uuid4()),
        "triggered_at": datetime.now(timezone.utc).isoformat(),
        "tickers": tickers,
        "errors": [],
        "timing": {},
    }
    result = await pipeline.ainvoke(initial_state)
    return result
