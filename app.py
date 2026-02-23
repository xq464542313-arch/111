from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src import db
from src.analyzer import generate_summary, group_compare, overall_metrics, paired_compare, question_stats
from src.analyzer_exam import score_exam
from src.charts import bar_distribution, box_group
from src.forms.builder import render_builder
from src.forms.collector import render_fill
from src.importer import normalize_import
from src.profiler import data_quality, infer_question_types
from src.report_writer import write_report
from src.text_insights import analyze_open_text

st.set_page_config(page_title="企业培训问卷分析系统", layout="wide")
db.init_db()


@st.cache_data
def load_file(uploaded_file):
    if uploaded_file.name.lower().endswith(".csv"):
        return pd.read_csv(uploaded_file)
    return pd.read_excel(uploaded_file)


def page_home():
    st.title("企业培训问卷+数据分析一体化应用")
    st.caption("小白友好版：模板建问卷、发链接收集、自动分析、一键导出领导报告。")
    st.info("建议先在 sample_data/ 使用示例数据体验分析流程。")


def page_manage():
    st.header("问卷列表管理")
    forms = db.list_forms()
    if not forms:
        st.warning("暂无问卷，请先到“新建问卷”创建。")
        return
    for f in forms:
        with st.expander(f"{f['title']} | 回收:{f['response_count']} | {'启用' if f['active'] else '停用'}"):
            fill_link = f"?page=填写问卷&form_id={f['id']}"
            st.code(fill_link)
            c1, c2, c3, c4 = st.columns(4)
            if c1.button("导出CSV", key=f"csv_{f['id']}"):
                df = db.export_form_data(f["id"])
                st.download_button("下载CSV", data=df.to_csv(index=False).encode("utf-8-sig"), file_name=f"{f['id']}.csv", mime="text/csv", key=f"d1_{f['id']}")
            if c2.button("导出Excel", key=f"xlsx_{f['id']}"):
                df = db.export_form_data(f["id"])
                tmp = Path("sample_data") / f"{f['id']}_raw.xlsx"
                df.to_excel(tmp, index=False)
                st.download_button("下载Excel", data=tmp.read_bytes(), file_name=tmp.name, key=f"d2_{f['id']}")
            if c3.button("启用/停用", key=f"act_{f['id']}"):
                db.set_form_active(f["id"], not bool(f["active"]))
                st.rerun()
            if c4.button("删除", key=f"del_{f['id']}"):
                db.delete_form(f["id"])
                st.rerun()


def _analysis_flow(df: pd.DataFrame, source_name: str):
    st.subheader(f"分析数据源：{source_name}")
    st.write(f"样本量：{len(df)}，字段数：{len(df.columns)}")
    with st.expander("字段映射（可修正）", expanded=True):
        cols = [""] + list(df.columns)
        id_col = st.selectbox("ID字段", cols, index=cols.index("受访者ID") if "受访者ID" in cols else 0)
        group_col = st.selectbox("分组字段（部门/岗位等）", cols, index=cols.index("部门") if "部门" in cols else 0)
        text_col = st.selectbox("开放题字段", cols, index=cols.index("开放反馈") if "开放反馈" in cols else 0)

    type_map = infer_question_types(df)
    st.dataframe(data_quality(df), use_container_width=True)

    metrics = overall_metrics(df, type_map)
    m1, m2, m3 = st.columns(3)
    m1.metric("样本量", metrics.get("样本量"))
    m2.metric("总体均值", metrics.get("总体均值"))
    m3.metric("NPS", metrics.get("NPS"))

    q_stats = question_stats(df, type_map)
    st.dataframe(q_stats, use_container_width=True)

    comp_df = pd.DataFrame()
    comp_msg = ""
    score_cols = [c for c in df.columns if c not in {id_col, group_col, text_col} and pd.to_numeric(df[c], errors="coerce").notna().mean() > 0.6]
    score_col = st.selectbox("对比得分字段", [""] + score_cols)
    if group_col and score_col:
        comp_df, comp_msg = group_compare(df, group_col, score_col)
        st.write(comp_msg)
        st.dataframe(comp_df, use_container_width=True)
        st.plotly_chart(bar_distribution(df, group_col), use_container_width=True)
        st.plotly_chart(box_group(df, group_col, score_col), use_container_width=True)

    exam_df = pd.DataFrame()
    if st.checkbox("尝试考试评分（适用于考试问卷）"):
        _, qs = db.get_form(st.text_input("若来自系统问卷，请输入问卷ID用于读取答案", value=""))
        if qs:
            scored, exam_df = score_exam(df, qs)
            st.dataframe(exam_df, use_container_width=True)
            df = scored

    freq_df, theme_df = pd.DataFrame(), pd.DataFrame()
    if text_col:
        freq_df, theme_df = analyze_open_text(df[text_col])
        c1, c2 = st.columns(2)
        c1.dataframe(freq_df, use_container_width=True)
        c2.dataframe(theme_df, use_container_width=True)

    summary = generate_summary(metrics, q_stats, comp_df, theme_df)
    st.text_area("Executive Summary（自动生成）", value=summary, height=220)

    if st.checkbox("训前-训后配对对比"):
        pre_file = st.file_uploader("上传训前数据", type=["csv", "xlsx"], key="pre")
        post_file = st.file_uploader("上传训后数据", type=["csv", "xlsx"], key="post")
        if pre_file and post_file and id_col:
            pre_df = normalize_import(load_file(pre_file))
            post_df = normalize_import(load_file(post_file))
            compare_cols = [c for c in pre_df.columns if c in post_df.columns and c != id_col][:6]
            paired = paired_compare(pre_df, post_df, id_col, compare_cols)
            st.dataframe(paired, use_container_width=True)

    if st.button("一键生成report.xlsx"):
        out = write_report(
            "sample_data/report.xlsx",
            summary,
            data_quality(df),
            q_stats,
            comp_df,
            exam_df,
            theme_df if not theme_df.empty else freq_df,
            df,
        )
        st.success(f"已生成：{out}")
        st.download_button("下载 report.xlsx", data=Path(out).read_bytes(), file_name="report.xlsx")


def page_analysis():
    st.header("导入数据分析")
    st.write("支持系统内问卷数据、外部Excel/CSV，自动识别宽表/长表。")

    source = st.radio("数据来源", ["系统内问卷", "上传外部文件"], horizontal=True)
    if source == "系统内问卷":
        forms = db.list_forms()
        options = [f["id"] for f in forms]
        if not options:
            st.warning("暂无系统问卷数据")
            return
        form_id = st.selectbox("选择问卷ID", options)
        df = db.export_form_data(form_id)
        if df.empty:
            st.warning("该问卷暂无回收数据")
            return
        _analysis_flow(df, f"系统问卷 {form_id}")
    else:
        f = st.file_uploader("上传Excel/CSV", type=["csv", "xlsx"])
        if f:
            raw = load_file(f)
            norm = normalize_import(raw)
            _analysis_flow(norm, f.name)


def page_download():
    st.header("报告下载")
    report = Path("sample_data/report.xlsx")
    if report.exists():
        st.download_button("下载最新 report.xlsx", data=report.read_bytes(), file_name=report.name)
    else:
        st.info("尚未生成报告，请先在“导入数据分析”页点击一键生成。")


PAGES = {
    "首页": page_home,
    "新建问卷": render_builder,
    "问卷列表": page_manage,
    "填写问卷": render_fill,
    "数据分析": page_analysis,
    "下载中心": page_download,
}

page = st.query_params.get("page", "首页")
if page not in PAGES:
    page = st.sidebar.selectbox("选择页面", list(PAGES.keys()))
else:
    page = st.sidebar.selectbox("选择页面", list(PAGES.keys()), index=list(PAGES.keys()).index(page))

PAGES[page]()
