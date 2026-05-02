from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_price_csv(path_or_buffer) -> pd.DataFrame:
    """Load wide price CSV. Expected columns: date + one column per asset."""
    prices = pd.read_csv(path_or_buffer)
    date_column = _find_date_column(prices)
    prices[date_column] = pd.to_datetime(prices[date_column], errors="coerce")
    prices = prices.dropna(subset=[date_column]).set_index(date_column).sort_index()
    prices = prices.apply(pd.to_numeric, errors="coerce")
    prices = prices.dropna(axis=1, how="all").ffill().dropna(how="any")
    if prices.empty:
        source = getattr(path_or_buffer, "name", str(path_or_buffer))
        raise ValueError(f"No usable price data in {Path(source).name}.")
    return prices


def _find_date_column(frame: pd.DataFrame) -> str:
    candidates = [c for c in frame.columns if str(c).strip().lower() in {"date", "datetime", "timestamp"}]
    if candidates:
        return candidates[0]
    return frame.columns[0]
