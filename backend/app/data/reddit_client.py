"""
Reddit Client — PRAW wrapper for social sentiment scraping
"""
from typing import List, Dict
from app.core.config import settings


class RedditClient:
    """
    Scrapes Reddit for ticker mentions in financial subreddits.

    Subreddits monitored: r/wallstreetbets, r/stocks, r/investing
    """

    SUBREDDITS = ["wallstreetbets", "stocks", "investing"]

    def __init__(self):
        self._client = None

    def _get_client(self):
        """Lazy-init PRAW client to avoid startup errors if credentials missing."""
        if self._client is None and settings.REDDIT_CLIENT_ID:
            try:
                import praw
                self._client = praw.Reddit(
                    client_id=settings.REDDIT_CLIENT_ID,
                    client_secret=settings.REDDIT_CLIENT_SECRET,
                    user_agent=settings.REDDIT_USER_AGENT,
                )
            except Exception as e:
                print(f"[RedditClient] Failed to init PRAW: {e}")
        return self._client

    async def get_mentions(
        self,
        ticker: str,
        limit: int = 25,
    ) -> List[Dict]:
        """
        Search Reddit for recent posts mentioning the ticker.

        TODO (Phase 2): Use PRAW to search across SUBREDDITS,
        return list of {title, body, score, created_utc, subreddit}.
        """
        # PLACEHOLDER — returns empty until Phase 2
        return []
