"""
News Data Client — NewsAPI wrapper
"""
import httpx
from typing import List, Dict, Optional
from app.core.config import settings


class NewsClient:
    """Fetches financial headlines from NewsAPI."""

    BASE_URL = "https://newsapi.org/v2"

    def __init__(self):
        self.api_key = settings.NEWS_API_KEY

    async def get_headlines(
        self,
        ticker: str,
        hours_back: int = 24,
        max_results: int = 20,
    ) -> List[Dict]:
        """
        Fetch recent headlines mentioning a ticker.

        TODO (Phase 2): Call GET /everything with:
          q={ticker}, sortBy=relevancy, language=en,
          from={now - hours_back}h, pageSize={max_results}
        """
        if not self.api_key:
            return []  # No API key — return empty

        # PLACEHOLDER — returns empty until Phase 2 implementation
        return []
