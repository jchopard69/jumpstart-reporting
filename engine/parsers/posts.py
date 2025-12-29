import io
from typing import List

import pandas as pd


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


def read_posts_csv(uploaded_file) -> pd.DataFrame:
    df = _read_csv_bytes(uploaded_file)
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df
