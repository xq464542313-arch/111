from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def compute_nps(series: pd.Series) -> dict:
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return {"nps": np.nan, "promoter": 0, "passive": 0, "detractor": 0}
    promoter = (s >= 9).mean()
    passive = ((s >= 7) & (s <= 8)).mean()
    detractor = (s <= 6).mean()
    return {"nps": round((promoter - detractor) * 100, 2), "promoter": promoter, "passive": passive, "detractor": detractor}


def overall_metrics(df: pd.DataFrame, type_map: dict[str, str]) -> dict:
    numeric_cols = [c for c, t in type_map.items() if t in {"nps_or_scale", "number"} and c in df.columns]
    mean_score = float(pd.to_numeric(df[numeric_cols].stack(), errors="coerce").mean()) if numeric_cols else np.nan
    nps_col = next((c for c in df.columns if "NPS" in c.upper() or "推荐" in c), None)
    nps = compute_nps(df[nps_col]) if nps_col else {"nps": np.nan, "promoter": np.nan, "passive": np.nan, "detractor": np.nan}
    return {
        "样本量": len(df),
        "总体均值": round(mean_score, 2) if pd.notna(mean_score) else np.nan,
        "NPS": nps["nps"],
    }


def question_stats(df: pd.DataFrame, type_map: dict[str, str]) -> pd.DataFrame:
    rows = []
    for c, t in type_map.items():
        if t == "meta" or c not in df.columns:
            continue
        s = df[c]
        if t in {"nps_or_scale", "number"}:
            v = pd.to_numeric(s, errors="coerce")
            rows.append({"题目": c, "类型": t, "均值": round(v.mean(), 2), "标准差": round(v.std(), 2), "有效样本": v.notna().sum()})
        else:
            rows.append({"题目": c, "类型": t, "Top1": s.astype(str).value_counts(dropna=True).head(1).index.tolist()[0] if s.notna().any() else "", "有效样本": s.notna().sum()})
    return pd.DataFrame(rows)


def group_compare(df: pd.DataFrame, group_col: str, score_col: str) -> tuple[pd.DataFrame, str]:
    if group_col not in df.columns or score_col not in df.columns:
        return pd.DataFrame(), "分组字段或得分字段不存在"
    tmp = df[[group_col, score_col]].dropna().copy()
    tmp[score_col] = pd.to_numeric(tmp[score_col], errors="coerce")
    pv = tmp.groupby(group_col)[score_col].agg(["count", "mean", "median", "std"]).reset_index()
    msg = "样本不足，跳过显著性检验"
    groups = [g[score_col].dropna().values for _, g in tmp.groupby(group_col) if len(g) >= 5]
    if len(groups) == 2:
        _, p = stats.ttest_ind(groups[0], groups[1], equal_var=False)
        msg = f"t-test p值={p:.4f}"
    elif len(groups) > 2:
        _, p = stats.f_oneway(*groups)
        msg = f"ANOVA p值={p:.4f}"
    return pv, msg


def paired_compare(pre_df: pd.DataFrame, post_df: pd.DataFrame, id_col: str, compare_cols: list[str]) -> pd.DataFrame:
    if id_col not in pre_df.columns or id_col not in post_df.columns:
        return pd.DataFrame()
    merged = pre_df[[id_col] + compare_cols].merge(post_df[[id_col] + compare_cols], on=id_col, suffixes=("_pre", "_post"))
    rows = []
    for c in compare_cols:
        a = pd.to_numeric(merged[f"{c}_pre"], errors="coerce")
        b = pd.to_numeric(merged[f"{c}_post"], errors="coerce")
        valid = a.notna() & b.notna()
        if valid.sum() < 5:
            continue
        d = b[valid] - a[valid]
        _, p = stats.ttest_rel(a[valid], b[valid])
        rows.append({"指标": c, "训前均值": round(a[valid].mean(), 2), "训后均值": round(b[valid].mean(), 2), "变化": round(d.mean(), 2), "p值": round(p, 4)})
    return pd.DataFrame(rows).sort_values("变化", ascending=False)


def generate_summary(metrics: dict, qs: pd.DataFrame, group_df: pd.DataFrame | None, themes: pd.DataFrame | None) -> str:
    top3 = qs.sort_values("均值", ascending=False).head(3)["题目"].tolist() if "均值" in qs.columns else []
    bottom3 = qs.sort_values("均值", ascending=True).head(3)["题目"].tolist() if "均值" in qs.columns else []
    low_group = "无"
    if group_df is not None and not group_df.empty and "mean" in group_df.columns:
        low_group = str(group_df.sort_values("mean").iloc[0, 0])
    theme_text = "、".join(themes["关键词"].head(3).tolist()) if themes is not None and not themes.empty else "暂无"
    return (
        f"总体样本{metrics.get('样本量', 0)}份，总体均值{metrics.get('总体均值', 'NA')}，NPS={metrics.get('NPS', 'NA')}。\n"
        f"亮点：{';'.join(top3) if top3 else '暂无'}。\n"
        f"风险：{';'.join(bottom3) if bottom3 else '暂无'}。\n"
        f"关键低分人群：{low_group}。\n"
        f"开放题主题Top3：{theme_text}。\n"
        "建议：优化课程内容案例贴合业务；控制节奏并增加互动演练；强化训后30/60/90天跟踪与作业复盘。"
    )
