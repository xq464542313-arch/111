from __future__ import annotations

import pandas as pd


def detect_table_shape(df: pd.DataFrame) -> str:
    cols = {c.lower() for c in df.columns}
    if {"题目", "答案"}.issubset(cols) or {"question", "answer"}.issubset(cols):
        return "long"
    if len(df.columns) <= 4 and any("题目" in c for c in df.columns):
        return "long"
    return "wide"


def normalize_import(df: pd.DataFrame, id_col: str | None = None, q_col: str = "题目", a_col: str = "答案") -> pd.DataFrame:
    shape = detect_table_shape(df)
    if shape == "wide":
        return df.copy()
    if id_col is None:
        if "受访者ID" in df.columns:
            id_col = "受访者ID"
        else:
            id_col = df.columns[0]
    wide = df.pivot_table(index=id_col, columns=q_col, values=a_col, aggfunc="first").reset_index()
    return wide
