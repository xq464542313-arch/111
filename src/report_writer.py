from __future__ import annotations

from pathlib import Path

import pandas as pd


def write_report(
    out_path: str,
    summary_text: str,
    profile_df: pd.DataFrame,
    q_stats_df: pd.DataFrame,
    group_df: pd.DataFrame,
    exam_df: pd.DataFrame,
    text_df: pd.DataFrame,
    raw_df: pd.DataFrame,
) -> str:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out_path, engine="xlsxwriter") as writer:
        pd.DataFrame({"Executive Summary": [summary_text]}).to_excel(writer, sheet_name="概览与结论", index=False)
        profile_df.to_excel(writer, sheet_name="样本画像", index=False)
        q_stats_df.to_excel(writer, sheet_name="题目统计", index=False)
        group_df.to_excel(writer, sheet_name="分组对比", index=False)
        exam_df.to_excel(writer, sheet_name="考试分析", index=False)
        text_df.to_excel(writer, sheet_name="开放题洞察", index=False)
        raw_df.to_excel(writer, sheet_name="原始数据", index=False)

        workbook = writer.book
        ws = writer.sheets["概览与结论"]
        fmt = workbook.add_format({"text_wrap": True, "valign": "top"})
        ws.set_column("A:A", 120, fmt)
        ws.set_row(1, 160)
    return out_path
