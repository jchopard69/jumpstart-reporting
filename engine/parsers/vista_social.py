import io
from typing import Dict, List, Tuple

import pandas as pd


COLUMN_ALIASES: Dict[str, List[str]] = {
    "date": ["date", "day", "jour", "date (utc)"],
    "followers": ["followers", "fans", "abonnés", "abonnes"],
    "posts": ["posts", "post", "publications"],
    "impressions": ["impressions", "impression", "impr."],
    "interactions": ["interactions", "interaction", "engagement", "engagements"],
    "reach": ["reach", "accounts reached", "accounts_reached", "comptes touchés", "comptes_touches"],
}


def _normalize_key(value: str) -> str:
    return " ".join(str(value).strip().lower().replace("_", " ").replace("-", " ").split())


def _read_csv_bytes(uploaded_file) -> pd.DataFrame:
    data = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    encodings = ["utf-8-sig", "utf-8", "latin-1", "utf-16"]
    last_error = None
    for enc in encodings:
        try:
            return pd.read_csv(io.BytesIO(data), encoding=enc)
        except Exception as exc:
            last_error = exc
    raise ValueError(f"Impossible de lire le CSV (encodage). Detail: {last_error}")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    normalized = {_normalize_key(c): c for c in df.columns}
    rename_map = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in [canonical] + aliases:
            key = _normalize_key(alias)
            if key in normalized:
                rename_map[normalized[key]] = canonical
                break
    df = df.rename(columns=rename_map)
    df.columns = [_normalize_key(c) for c in df.columns]
    return df


def parse_vista_csv(uploaded_file, required_metrics: List[str]) -> Tuple[pd.DataFrame, List[str]]:
    df = _read_csv_bytes(uploaded_file)
    df = normalize_columns(df)

    issues: List[str] = []

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        if df["date"].isna().all():
            issues.append("Colonne date invalide (format non reconnu).")
        else:
            df = df.sort_values("date")

    missing = [m for m in required_metrics if m not in df.columns]
    for metric in missing:
        aliases = ", ".join(COLUMN_ALIASES.get(metric, [])) or metric
        issues.append(f"Colonne manquante pour '{metric}' (attendu: {aliases}).")

    return df, issues


def read_vista_files(files: List, required_metrics: List[str]) -> Tuple[pd.DataFrame, List[str]]:
    dfs = []
    issues: List[str] = []
    for f in files:
        df, per_file_issues = parse_vista_csv(f, [])
        dfs.append(df)
        issues.extend(per_file_issues)
    if not dfs:
        return pd.DataFrame(), issues
    out = pd.concat(dfs, ignore_index=True)
    missing = [m for m in required_metrics if m not in out.columns]
    for metric in missing:
        aliases = ", ".join(COLUMN_ALIASES.get(metric, [])) or metric
        issues.append(f"Colonne manquante pour '{metric}' (attendu: {aliases}).")
    if "date" in out.columns:
        out["date"] = pd.to_datetime(out["date"], errors="coerce")
        out = out.sort_values("date")
    return out, issues
