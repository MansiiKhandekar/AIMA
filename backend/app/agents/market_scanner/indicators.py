"""
Technical Indicators for Market Scanner Agent.

Provides calculations for:
- Moving Averages (SMA/EMA)
- Relative Strength Index (RSI)
- Volume Spike Detection
- Breakout Level Detection (Resistance/Support)

Uses pandas and numpy. Keeps code modular and clean.
"""

from typing import Dict
import numpy as np
import pandas as pd


def calculate_moving_average(
    series: pd.Series, window: int = 20, ma_type: str = "SMA"
) -> pd.Series:
    """
    Calculate Simple or Exponential Moving Average.

    Args:
        series: Pandas Series of prices (e.g., Close).
        window: Period window for calculations.
        ma_type: 'SMA' or 'EMA'.

    Returns:
        Pandas Series representing the moving average.
    """
    if window <= 0:
        raise ValueError("Window must be positive and greater than 0.")
    
    if ma_type.upper() == "EMA":
        return series.ewm(span=window, adjust=False).mean()
    return series.rolling(window=window).mean()


def calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """
    Calculate the Relative Strength Index (RSI) using Wilder's smoothing technique.

    Args:
        series: Pandas Series of closing prices.
        window: Lookback period (default 14).

    Returns:
        Pandas Series with RSI values (0-100).
    """
    if len(series) < window:
        return pd.Series(np.nan, index=series.index)

    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Wilder's exponential moving average
    avg_gain = gain.ewm(com=window - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=window - 1, adjust=False).mean()

    # Avoid division by zero
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    return rsi.fillna(50.0)


def detect_volume_spike(
    volume_series: pd.Series, window: int = 20
) -> pd.Series:
    """
    Calculate volume ratio of current volume to its rolling average.

    Args:
        volume_series: Pandas Series of volumes.
        window: Lookback period for average volume.

    Returns:
        Pandas Series representing the volume ratio (current / avg).
    """
    if len(volume_series) < window:
        return pd.Series(1.0, index=volume_series.index)

    # Avoid look-ahead bias by calculating rolling average of the prior volumes
    avg_volume = volume_series.shift(1).rolling(window=window).mean()
    
    # Calculate ratio, avoiding division by zero
    volume_ratio = volume_series / avg_volume.replace(0, np.nan)
    return volume_ratio.fillna(1.0)


def detect_breakout_levels(
    high_series: pd.Series,
    low_series: pd.Series,
    window: int = 20
) -> Dict[str, pd.Series]:
    """
    Calculate breakout levels (Resistance and Support) over a lookback window.
    Excludes the current period to prevent look-ahead bias.

    Args:
        high_series: Pandas Series of high prices.
        low_series: Pandas Series of low prices.
        window: Lookback period for finding max high/min low.

    Returns:
        Dictionary containing:
            - 'resistance': pd.Series of rolling highs.
            - 'support': pd.Series of rolling lows.
    """
    if len(high_series) < window or len(low_series) < window:
        return {
            "resistance": pd.Series(np.nan, index=high_series.index),
            "support": pd.Series(np.nan, index=low_series.index),
        }

    # Shift by 1 to exclude current period's high/low
    resistance = high_series.shift(1).rolling(window=window).max()
    support = low_series.shift(1).rolling(window=window).min()

    return {
        "resistance": resistance,
        "support": support,
    }
