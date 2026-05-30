"""
Sentiment Intelligence Agent — Service
Analyzes news and social sentiment for breakout candidates.

Phase 1: Scaffold. Phase 2: Wire NewsAPI + Reddit + VADER/LLM scoring.
"""
from typing import Any, Dict, List

from app.agents.base_agent import BaseAgent
from app.agents.sentiment_agent.schemas import SentimentResult, SentimentAgentOutput


class SentimentAgent(BaseAgent):
    """
    Agent 2: Enriches breakout candidates with market sentiment.

    Responsibilities:
    - Fetch last 24h headlines per ticker (NewsAPI)
    - Scrape Reddit mentions (WSB, r/stocks, r/investing)
    - Score sentiment per text chunk (VADER or LLM)
    - Aggregate: bullish_pct, bearish_pct, neutral_pct
    - Extract top catalysts (earnings, upgrades, macro events)
    - Label: BULLISH | BEARISH | NEUTRAL | MIXED
    """

    name = "SentimentAgent"

    async def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze sentiment for all breakout_candidates in state.

        Reads:  state['breakout_candidates']  (List of dicts)
        Writes: state['sentiment_map']         (Dict[ticker, SentimentResult])
        """
        candidates: List[dict] = state.get("breakout_candidates", [])
        sentiment_map: Dict[str, dict] = {}

        for candidate in candidates:
            ticker = candidate["ticker"]
            result = await self._analyze_sentiment(ticker)
            sentiment_map[ticker] = result.model_dump()

        state["sentiment_map"] = sentiment_map
        return state

    async def _analyze_sentiment(self, ticker: str) -> SentimentResult:
        """
        TODO (Phase 2):
        1. Call NewsAPI: GET /everything?q={ticker}&from=24h&sortBy=relevancy
        2. Call PRAW: search r/wallstreetbets + r/stocks for ticker
        3. Score each text with VADER SentimentIntensityAnalyzer
        4. Aggregate compound scores into bullish/bearish/neutral %
        5. Extract catalysts using keyword matching or LLM extraction
        6. Assign label: BULLISH if bullish_pct > 0.6, BEARISH if < 0.3, else MIXED
        """
        # PLACEHOLDER — neutral default until Phase 2
        return SentimentResult(
            ticker=ticker,
            bullish_pct=0.5,
            bearish_pct=0.25,
            neutral_pct=0.25,
            sentiment_label="NEUTRAL",
        )
