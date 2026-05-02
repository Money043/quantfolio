from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


FINANCIAL_ALIASES: dict[str, tuple[str, ...]] = {
    "date": ("period", "date", "month", "quarter", "year"),
    "revenue": ("revenue", "sales", "income", "turnover", "gross sales", "net sales"),
    "cogs": ("cogs", "direct cost", "direct costs", "cost of goods sold", "cost of sales", "purchase cost"),
    "opex": ("opex", "operating expense", "operating expenses", "admin cost", "admin costs", "salaries", "rent", "marketing"),
    "net_profit": ("net profit", "profit after tax", "pat", "profit", "net income"),
    "cash_inflow": ("cash inflow", "receipts", "collections", "cash received"),
    "cash_outflow": ("cash outflow", "payments", "cash paid"),
    "bank_balance": ("bank balance", "cash balance", "closing balance"),
    "operating_cash_flow": ("operating cash flow", "operating_cash_flow", "ocf", "cash flow"),
}


@dataclass(frozen=True)
class ParseResult:
    """Parsed financial table plus warnings and detected column mapping."""

    data: pd.DataFrame
    mapping: dict[str, str]
    warnings: list[str]


def parse_financials(path_or_buffer: Any, column_mapping: dict[str, str] | None = None) -> ParseResult:
    """Parse messy financial statement into normalized columns."""
    frame = _read_table(path_or_buffer)
    warnings = validate_raw_file(frame)
    mapping = column_mapping or infer_column_mapping(frame, FINANCIAL_ALIASES)
    required = ["date", "revenue"]
    missing = [col for col in required if col not in mapping]
    if missing:
        warnings.append(f"Missing required fields: {', '.join(missing)}. Use column mapping.")
    if "date" not in mapping:
        return ParseResult(pd.DataFrame(), mapping, warnings)

    out = pd.DataFrame(index=frame.index)
    out["date"] = pd.to_datetime(frame[mapping["date"]], errors="coerce")
    for col in [
        "revenue",
        "cogs",
        "opex",
        "net_profit",
        "cash_inflow",
        "cash_outflow",
        "bank_balance",
        "operating_cash_flow",
    ]:
        out[col] = _numeric(frame[mapping[col]]) if col in mapping else 0.0
    if "operating_cash_flow" not in mapping:
        out["operating_cash_flow"] = out["cash_inflow"] - out["cash_outflow"]
    out = out.dropna(subset=["date"]).set_index("date").sort_index()
    if out.index.duplicated().any():
        warnings.append("Duplicate dates found. Rows were combined by date.")
        out = out.groupby(level=0).sum(numeric_only=True)
    if (out["revenue"] < 0).any():
        warnings.append("Negative revenue found. Check signs or refunds.")
    if (out[["revenue", "cogs", "opex"]].abs() > 1e12).any().any():
        warnings.append("Very large values found. Check currency units.")
    if out.empty:
        warnings.append("No valid dated financial rows found.")
    return ParseResult(out, mapping, warnings)


def parse_expenses(path_or_buffer: Any) -> ParseResult:
    """Parse expense file into date/category/vendor/amount."""
    frame = _read_table(path_or_buffer)
    warnings = validate_raw_file(frame)
    aliases = {
        "date": ("date", "period", "month"),
        "category": ("category", "expense category", "expense_category", "type", "description"),
        "vendor": ("vendor", "supplier", "merchant", "description"),
        "amount": ("amount", "cost", "expense", "debit", "payment"),
    }
    mapping = infer_column_mapping(frame, aliases)
    if "date" not in mapping or "amount" not in mapping:
        warnings.append("Expense file needs date and amount columns.")
        return ParseResult(pd.DataFrame(columns=["date", "category", "vendor", "amount"]), mapping, warnings)
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(frame[mapping["date"]], errors="coerce"),
            "category": frame[mapping.get("category", mapping.get("vendor", mapping["amount"]))].astype(str),
            "vendor": frame[mapping.get("vendor", mapping.get("category", mapping["amount"]))].astype(str),
            "amount": _numeric(frame[mapping["amount"]]).abs(),
        }
    ).dropna(subset=["date"])
    return ParseResult(out, mapping, warnings)


def parse_bank_statement(path_or_buffer: Any) -> ParseResult:
    """Parse bank statement into date/description/amount/balance."""
    frame = _read_table(path_or_buffer)
    warnings = validate_raw_file(frame)
    aliases = {
        "date": ("date", "transaction date", "txn date", "value date"),
        "description": ("description", "narration", "memo", "particulars"),
        "amount": ("amount", "net amount"),
        "debit": ("debit", "withdrawal", "paid out"),
        "credit": ("credit", "deposit", "paid in"),
        "balance": ("balance", "closing balance", "bank balance"),
    }
    mapping = infer_column_mapping(frame, aliases)
    if "date" not in mapping:
        warnings.append("Bank statement needs a date column.")
        return ParseResult(pd.DataFrame(columns=["date", "description", "amount", "balance"]), mapping, warnings)
    if "amount" in mapping:
        amount = _numeric(frame[mapping["amount"]])
    else:
        amount = _numeric(frame[mapping["credit"]]) if "credit" in mapping else pd.Series(0.0, index=frame.index)
        if "debit" in mapping:
            amount -= _numeric(frame[mapping["debit"]]).abs()
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(frame[mapping["date"]], errors="coerce"),
            "description": frame[mapping["description"]].astype(str) if "description" in mapping else "",
            "amount": amount,
            "balance": _numeric(frame[mapping["balance"]]) if "balance" in mapping else 0.0,
        }
    ).dropna(subset=["date"])
    return ParseResult(out, mapping, warnings)


def infer_column_mapping(frame: pd.DataFrame, aliases: dict[str, tuple[str, ...]]) -> dict[str, str]:
    """Infer semantic column mapping from common business names."""
    normalized = {_norm(c): c for c in frame.columns}
    mapping = {}
    for target, names in aliases.items():
        for name in names:
            if _norm(name) in normalized:
                mapping[target] = normalized[_norm(name)]
                break
    return mapping


def validate_raw_file(frame: pd.DataFrame) -> list[str]:
    """Return friendly validation warnings for uploaded tables."""
    warnings = []
    if frame.empty:
        return ["File is empty."]
    if frame.shape[1] < 2:
        warnings.append("File has too few columns.")
    if frame.columns.duplicated().any():
        warnings.append("Duplicate column names found.")
    if frame.isna().mean().max() > 0.8:
        warnings.append("One or more columns are mostly blank.")
    return warnings


def _read_table(path_or_buffer: Any) -> pd.DataFrame:
    name = str(getattr(path_or_buffer, "name", path_or_buffer)).lower()
    try:
        if hasattr(path_or_buffer, "seek"):
            path_or_buffer.seek(0)
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(path_or_buffer)
        return pd.read_csv(path_or_buffer)
    except Exception as exc:
        raise ValueError(f"Unsupported or unreadable file: {exc}") from exc


def _numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.replace(",", "", regex=False), errors="coerce").fillna(0.0)


def _norm(value: object) -> str:
    return str(value).strip().lower().replace("_", " ").replace("-", " ")
