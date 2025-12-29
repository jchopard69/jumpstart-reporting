import pandas as pd

def read_csv(uploaded_file) -> pd.DataFrame:
    df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.sort_values("date")
    return df

def num(series):
    return pd.to_numeric(series, errors="coerce").fillna(0)

def sum_col(df: pd.DataFrame, col: str) -> float:
    return float(num(df[col]).sum()) if col in df.columns else 0.0

def last_col(df: pd.DataFrame, col: str) -> float:
    if col not in df.columns or len(df) == 0:
        return 0.0
    return float(num(df[col]).iloc[-1])

def pct_change(prev: float, cur: float):
    if prev == 0:
        return None
    return (cur - prev) / prev * 100.0

def fmt_int(x):
    """
    Formatage cohérent des nombres (format français)
    - Espaces pour les milliers
    - K pour milliers, M pour millions
    """
    try:
        x = float(x)
    except Exception:
        return str(x)
    
    if abs(x) >= 1_000_000:
        formatted = f"{x/1_000_000:.1f}M"
        return formatted.replace(".0M", "M")
    
    if abs(x) >= 10_000:
        return f"{int(round(x/1_000))}K"
    
    if abs(x) >= 1_000:
        formatted = f"{x/1_000:.1f}K"
        return formatted.replace(".0K", "K")
    
    return f"{int(round(x)):,}".replace(",", " ")

def fmt_pct(x):
    """Formatage cohérent des pourcentages avec signe"""
    if x is None:
        return "—"
    
    if abs(x - round(x)) < 0.1:
        formatted = f"{int(round(x))}%"
    else:
        formatted = f"{x:.1f}%"
    
    if x > 0:
        formatted = "+" + formatted
    
    return formatted

def fmt_delta(delta: float | str):
    """Formatage pour les deltas d'abonnés"""
    if delta == "—" or delta is None:
        return "—"
    
    try:
        delta = float(delta)
        if delta > 0:
            return f"+{fmt_int(delta)}"
        elif delta < 0:
            return f"-{fmt_int(abs(delta))}"
        else:
            return "0"
    except:
        return str(delta)
