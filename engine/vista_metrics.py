from .io_utils import sum_col, last_col, pct_change, fmt_int, fmt_pct, fmt_delta

def _first_sum(df, candidates):
    for c in candidates:
        if c in df.columns:
            return sum_col(df, c)
    return 0.0

def compute_profile_month(df) -> dict:
    interactions = sum_col(df, "engagement") if "engagement" in df.columns else sum_col(df, "interactions")
    reach = _first_sum(df, ["reach", "accounts reached", "accounts_reached", "comptes touchés", "comptes_touches"])

    return {
        "followers": last_col(df, "followers"),
        "posts": sum_col(df, "posts"),
        "impressions": sum_col(df, "impressions"),
        "interactions": interactions,
        "reach": reach
    }

def compute_deltas(cur: dict, prev: dict | None) -> dict:
    if prev is None:
        return {
            "followers_delta": "—",
            "impressions_delta_pct": "—",
            "interactions_delta_pct": "—",
            "reach_delta_pct": "—",
        }

    def g(d, key, default=0.0):
        return float(d.get(key, default)) if isinstance(d, dict) else default

    followers_delta_raw = g(cur, "followers") - g(prev, "followers")
    
    return {
        "followers_delta": fmt_delta(followers_delta_raw),
        "impressions_delta_pct": fmt_pct(pct_change(g(prev, "impressions"), g(cur, "impressions"))),
        "interactions_delta_pct": fmt_pct(pct_change(g(prev, "interactions"), g(cur, "interactions"))),
        "reach_delta_pct": fmt_pct(pct_change(g(prev, "reach"), g(cur, "reach"))),
    }
