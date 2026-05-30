"""
Market Data Client — yfinance wrapper
Fetches OHLCV and volume data for breakout analysis.
"""
import asyncio
from typing import Optional

import pandas as pd
import yfinance as yf


class MarketDataClient:
    """
    Async-friendly wrapper around yfinance.
    Runs yfinance (synchronous) in a thread pool to avoid blocking the event loop.
    """

    async def get_ohlcv(
        self,
        ticker: str,
        period: str = "3mo",
        interval: str = "1d",
    ) -> Optional[pd.DataFrame]:
        """
        Fetch OHLCV data for a ticker.

        Args:
            ticker:   Stock symbol (e.g., "AAPL")
            period:   Lookback period ("1mo", "3mo", "6mo", "1y")
            interval: Bar interval ("1d", "1h", "5m")

        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume
            Returns None if fetch fails.
        """
        try:
            df = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: yf.download(
                    ticker,
                    period=period,
                    interval=interval,
                    progress=False,
                    auto_adjust=True,
                ),
            )
            if df.empty:
                return None
            return df
        except Exception as e:
            print(f"[MarketDataClient] Failed to fetch {ticker}: {e}")
            return None

    async def get_current_price(self, ticker: str) -> Optional[float]:
        """Fetch the latest closing price for a ticker."""
        df = await self.get_ohlcv(ticker, period="5d", interval="1d")
        if df is None or df.empty:
            return None
        return float(df["Close"].iloc[-1])

    async def get_volume_ratio(self, ticker: str, lookback_days: int = 20) -> Optional[float]:
        """
        Compute current volume / N-day average volume.
        A ratio > 2.0 suggests strong institutional participation.
        """
        df = await self.get_ohlcv(ticker, period="3mo", interval="1d")
        if df is None or len(df) < lookback_days + 1:
            return None
        avg_volume = float(df["Volume"].iloc[-lookback_days - 1 : -1].mean())
        current_volume = float(df["Volume"].iloc[-1])
        if avg_volume == 0:
            return None
        return round(current_volume / avg_volume, 4)
