from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from qpo.config import OptimizationConfig


@dataclass(frozen=True)
class AssetMetadata:
    sectors: pd.Series
    liquidity: pd.Series


def load_asset_metadata(path_or_buffer, assets: list[str]) -> AssetMetadata:
    frame = pd.read_csv(path_or_buffer)
    cols = {str(c).lower(): c for c in frame.columns}
    asset_col = cols.get("asset") or frame.columns[0]
    sector_col = cols.get("sector")
    liquidity_col = cols.get("liquidity") or cols.get("avg_daily_value") or cols.get("adv")
    frame[asset_col] = frame[asset_col].astype(str)
    frame = frame.set_index(asset_col)
    sectors = frame[sector_col].astype(str) if sector_col else pd.Series("Unknown", index=frame.index)
    liquidity = (
        pd.to_numeric(frame[liquidity_col], errors="coerce").fillna(0.0)
        if liquidity_col
        else pd.Series(float("inf"), index=frame.index)
    )
    return AssetMetadata(sectors=sectors.reindex(assets), liquidity=liquidity.reindex(assets).fillna(0.0))


def apply_real_world_constraints(
    weights: pd.Series,
    config: OptimizationConfig,
    metadata: AssetMetadata | None = None,
    previous_weights: pd.Series | None = None,
) -> pd.Series:
    weights = weights.copy().clip(lower=0.0)
    if metadata and config.min_liquidity > 0:
        weights.loc[metadata.liquidity[metadata.liquidity < config.min_liquidity].index] = 0.0
    if metadata and config.sector_max_weight:
        weights = _cap_sectors(weights, metadata.sectors, config.sector_max_weight)
    if previous_weights is not None and config.turnover_limit is not None:
        weights = _limit_turnover(weights, previous_weights.reindex(weights.index).fillna(0.0), config.turnover_limit)
    if config.min_lot_size > 0:
        weights = (weights / config.min_lot_size).round() * config.min_lot_size
    return _normalize(weights)


def _cap_sectors(weights: pd.Series, sectors: pd.Series, cap: float) -> pd.Series:
    adjusted = weights.copy()
    for sector, members in sectors.dropna().groupby(sectors.dropna()).groups.items():
        total = adjusted.loc[members].sum()
        if total > cap:
            adjusted.loc[members] *= cap / total
    return adjusted


def _limit_turnover(weights: pd.Series, previous: pd.Series, limit: float) -> pd.Series:
    delta = weights - previous
    turnover = 0.5 * delta.abs().sum()
    if turnover <= limit:
        return weights
    blend = min(1.0, limit / turnover)
    return previous + blend * delta


def _normalize(weights: pd.Series) -> pd.Series:
    total = weights.sum()
    if total <= 0:
        return pd.Series(1 / len(weights), index=weights.index)
    return weights / total
