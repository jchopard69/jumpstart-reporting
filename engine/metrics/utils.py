import pandas as pd


def _num(series):
    return pd.to_numeric(series, errors="coerce")


def sum_col(df: pd.DataFrame, col: str):
    if col not in df.columns:
        return None
    series = _num(df[col])
    if series.notna().sum() == 0:
        return None
    return float(series.fillna(0).sum())


def last_col(df: pd.DataFrame, col: str):
    if col not in df.columns or len(df) == 0:
        return None
    series = _num(df[col])
    if series.notna().sum() == 0:
        return None
    return float(series.fillna(0).iloc[-1])


def pct_change(prev, cur):
    try:
        prev = float(prev)
        cur = float(cur)
    except Exception:
        return None
    if prev == 0:
        return None
    return (cur - prev) / prev * 100.0
