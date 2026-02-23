from __future__ import annotations

import re
from datetime import date

import streamlit as st

from src import db


PHONE_PATTERN = re.compile(r"(1\d{2})\d{4}(\d{4})")


def mask_text(text: str) -> str:
    return PHONE_PATTERN.sub(r"\1****\2", text)


def render_fill() -> None:
    st.subheader("填写问卷")
    params = st.query_params
    default_id = params.get("form_id", "")
    form_id = st.text_input("请输入问卷ID", value=default_id)
    if not form_id:
        return
    form, questions = db.get_form(form_id)
    if not form:
        st.error("未找到问卷，请检查ID")
        return
    if not form["active"]:
        st.warning("该问卷已停用")
        return

    st.markdown(f"### {form['title']}")
    st.write(form.get("description", ""))
    anonymous = st.checkbox("匿名提交", value=True)

    meta = {
        "姓名": st.text_input("姓名"),
        "工号": st.text_input("工号"),
        "手机号": st.text_input("手机号"),
        "部门": st.text_input("部门"),
        "岗位": st.text_input("岗位"),
        "级别": st.text_input("级别"),
        "地区": st.text_input("地区"),
        "批次": st.text_input("批次/班级"),
        "讲师": st.text_input("讲师"),
        "日期": str(st.date_input("日期", value=date.today())),
    }
    if meta["手机号"]:
        st.caption(f"脱敏预览：{mask_text(meta['手机号'])}")

    answers = {}
    with st.form(f"fill_{form_id}"):
        for q in questions:
            t = q["qtype"]
            label = q["title"] + (" *" if q.get("required") else "")
            if t in {"single", "exam_single", "exam_judge"}:
                answers[q["qid"]] = st.radio(label, q.get("options", []), index=None, key=f"{q['qid']}_r")
            elif t in {"multi", "exam_multi"}:
                answers[q["qid"]] = st.multiselect(label, q.get("options", []), key=f"{q['qid']}_m")
            elif t in {"scale", "nps"}:
                answers[q["qid"]] = st.slider(label, int(q.get("scale_min", 1)), int(q.get("scale_max", 5)), int(q.get("scale_min", 1)))
            elif t in {"number"}:
                answers[q["qid"]] = st.number_input(label, key=f"{q['qid']}_n")
            else:
                answers[q["qid"]] = st.text_area(label, key=f"{q['qid']}_t")

        ok = st.form_submit_button("提交")

    if ok:
        missing = [q["title"] for q in questions if q.get("required") and (answers.get(q["qid"]) in [None, "", []])]
        if missing:
            st.error(f"以下必填未完成：{'; '.join(missing)}")
            return
        respondent_id = None if anonymous else (meta.get("工号") or meta.get("手机号") or meta.get("姓名"))
        db.save_response(form_id, respondent_id, anonymous, meta, answers)
        st.success("提交成功，感谢参与！")
