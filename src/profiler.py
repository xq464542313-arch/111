from __future__ import annotations

import pandas as pd


META_CANDIDATES = ["姓名", "工号", "手机号", "部门", "岗位", "级别", "地区", "批次", "讲师", "日期", "受访者ID"]


def infer_question_types(df: pd.DataFrame) -> dict[str, str]:
    result = {}
    for col in df.columns:
        if col in META_CANDIDATES:
            result[col] = "meta"
            continue
        s = df[col].dropna()
        unique = s.astype(str).nunique()
        if unique <= 2 and set(s.astype(str).unique()).issubset({"正确", "错误", "True", "False", "0", "1"}):
            result[col] = "judge"
        elif s.apply(lambda x: isinstance(x, (int, float))).mean() > 0.8:
            mx, mn = pd.to_numeric(s, errors="coerce").max(), pd.to_numeric(s, errors="coerce").min()
            if mn >= 0 and mx <= 10:
                result[col] = "nps_or_scale"
            else:
                result[col] = "number"
        elif unique <= 8:
            result[col] = "single_or_multi"
        else:
            result[col] = "text"
    return result


def data_quality(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "字段": df.columns,
        "缺失率": [df[c].isna().mean() for c in df.columns],
        "唯一值数量": [df[c].nunique(dropna=True) for c in df.columns],
    }).sort_values("缺失率", ascending=False)
