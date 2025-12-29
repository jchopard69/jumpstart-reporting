from typing import Dict

from .formatting import fmt_delta, fmt_int, fmt_pct
from .utils import last_col, pct_change, sum_col


def compute_profile_month(df) -> Dict[str, float | None]:
    return {
        "followers": last_col(df, "followers"),
        "posts": sum_col(df, "posts"),
        "impressions": sum_col(df, "impressions"),
        "interactions": sum_col(df, "interactions"),
        "reach": sum_col(df, "reach"),
    }


def compute_deltas(cur: Dict[str, float | None], prev: Dict[str, float | None] | None):
    if not prev:
        return {
            "followers_delta": "—",
            "impressions_delta_pct": "—",
            "interactions_delta_pct": "—",
            "reach_delta_pct": "—",
        }

    followers_delta_raw = (
        cur.get("followers") - prev.get("followers")
        if cur.get("followers") is not None and prev.get("followers") is not None
        else None
    )

    return {
        "followers_delta": fmt_delta(followers_delta_raw),
        "impressions_delta_pct": fmt_pct(pct_change(prev.get("impressions"), cur.get("impressions"))),
        "interactions_delta_pct": fmt_pct(pct_change(prev.get("interactions"), cur.get("interactions"))),
        "reach_delta_pct": fmt_pct(pct_change(prev.get("reach"), cur.get("reach"))),
    }


def fmt_metric(value):
    if value is None:
        return "—"
    return fmt_int(value)
