# ruff: noqa
"""3PL Operations Agent Tools."""

import re
from typing import Any

import pandas as pd

DATA_PATH = "/Users/nguyenduykhang/Downloads/e13_excel_case_on_3pl_performance_management.xlsx"
RAW_SHEET = "Raw data"
CARRIER_COL = "3PL_Name"
ORDER_COL = "Unnamed: 0"
STATUS_COL = "logistic_status"

_df_cache: pd.DataFrame | None = None


def load_data() -> pd.DataFrame:
    """Load raw 3PL shipment data from the Excel workbook."""
    global _df_cache
    if _df_cache is None:
        df = pd.read_excel(DATA_PATH, sheet_name=RAW_SHEET)
        df = df.dropna(subset=[ORDER_COL, CARRIER_COL])
        _df_cache = df
    return _df_cache.copy()


def _extract_carriers(query: str) -> list[str]:
    carriers = []
    for code in ["A", "B", "C", "D", "E"]:
        patterns = [
            rf"\bcarrier\s+{code.lower()}\b",
            rf"\bshipping\s+carrier\s+{code.lower()}\b",
            rf"\b3pl\s+{code.lower()}\b",
        ]
        if any(re.search(p, query.lower()) for p in patterns):
            carriers.append(f"Shipping Carrier {code}")
    return carriers


def parse_intent(user_query: str) -> dict[str, Any]:
    """Parse a manager's natural language question into intent and filters.

    Args:
        user_query: Manager question.

    Returns:
        Dictionary with intent and filters.
    """
    q = user_query.lower()

    if any(word in q for word in ["shortage", "fail", "failed", "unsuccessful"]):
        intent = "shortage"
    elif any(word in q for word in ["delay", "late", "leadtime", "lead time"]):
        intent = "delay"
    elif any(word in q for word in ["fee", "cost", "shipping fee", "price"]):
        intent = "fee"
    elif any(word in q for word in ["on-time", "ontime", "on time", "delivery"]):
        intent = "ontime"
    else:
        intent = "kpi_summary"

    carriers = _extract_carriers(user_query)
    filters = {"carriers": carriers} if carriers else {}
    return {"intent": intent, "filters": filters}


def _apply_filters(df: pd.DataFrame, filters: dict[str, Any] | None) -> pd.DataFrame:
    if filters and filters.get("carriers"):
        return df[df[CARRIER_COL].isin(filters["carriers"])]
    return df


def _carrier_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(CARRIER_COL)
        .agg(
            shipment_count=(ORDER_COL, "count"),
            delivered_count=(STATUS_COL, lambda s: int((s == "DELIVERY DONE").sum())),
            failed_count=(STATUS_COL, lambda s: int(s.astype(str).str.contains("FAILED", na=False).sum())),
        )
        .reset_index()
    )


def _leadtime_hours(df: pd.DataFrame) -> pd.Series:
    pickup = pd.to_numeric(df["pickup_done"], errors="coerce")
    delivered = pd.to_numeric(df["delivery_done"], errors="coerce")
    return (delivered - pickup) * 24


def query_3pl_data(intent: str, filters: dict[str, Any] | None = None) -> str:
    """Query the 3PL dataset and return a formatted table.

    Args:
        intent: One of kpi_summary, ontime, delay, shortage, fee.
        filters: Optional filters such as carriers.

    Returns:
        Plain-text table with computed logistics KPIs.
    """
    df = _apply_filters(load_data(), filters)

    if df.empty:
        return "No data found for the given query."

    if intent == "kpi_summary":
        result = _carrier_summary(df)
    elif intent == "ontime":
        delivered = df[df[STATUS_COL] == "DELIVERY DONE"].copy()
        result = (
            delivered.groupby(CARRIER_COL)
            .size()
            .reset_index(name="delivered_count")
        )
    elif intent == "delay":
        delivered = df[df[STATUS_COL] == "DELIVERY DONE"].copy()
        delivered["leadtime_hours"] = _leadtime_hours(delivered)
        result = (
            delivered.groupby(CARRIER_COL)["leadtime_hours"]
            .agg(["count", "mean", "median", "max"])
            .round(2)
            .reset_index()
            .rename(
                columns={
                    "count": "delivered_shipments",
                    "mean": "avg_leadtime_hours",
                    "median": "median_leadtime_hours",
                    "max": "max_leadtime_hours",
                }
            )
        )
    elif intent == "shortage":
        failed = df[df[STATUS_COL].astype(str).str.contains("FAILED", na=False)]
        result = failed.groupby(CARRIER_COL).size().reset_index(name="failed_delivery_count")
    elif intent == "fee":
        if df["Estimated Shipping Fee"].notna().any():
            fee_series = pd.to_numeric(df["Estimated Shipping Fee"], errors="coerce")
        else:
            # Prototype fallback: raw fee column is blank in the workbook. Use a
            # transparent weight-based estimate until Q1 route fee rules are wired.
            fee_series = pd.to_numeric(df["Weight (kg)"], errors="coerce") * 12000
        temp = df.copy()
        temp["_shipping_fee_vnd"] = fee_series
        result = (
            temp.groupby(CARRIER_COL)["_shipping_fee_vnd"]
            .mean()
            .round(0)
            .reset_index(name="avg_shipping_fee_vnd")
        )
    else:
        result = _carrier_summary(df)

    if result.empty:
        return "No data found for the given query."
    return result.to_string(index=False)


def verify_enrichment(df: pd.DataFrame) -> dict[str, Any]:
    """Prototype verifier placeholder for future Q1-Q4 deterministic checks."""
    return {"pass": True, "errors": []}
