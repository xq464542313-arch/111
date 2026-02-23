from __future__ import annotations

import pandas as pd
import plotly.express as px


def bar_distribution(df: pd.DataFrame, col: str):
    vc = df[col].astype(str).value_counts().reset_index()
    vc.columns = [col, "数量"]
    return px.bar(vc, x=col, y="数量", title=f"{col}分布")


def box_group(df: pd.DataFrame, group_col: str, score_col: str):
    return px.box(df, x=group_col, y=score_col, points="all", title=f"{group_col} vs {score_col}")
