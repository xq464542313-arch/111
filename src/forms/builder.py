from __future__ import annotations

import uuid

import streamlit as st

from src import db
from src.forms.templates import get_template, list_templates


def render_builder() -> None:
    st.subheader("新建问卷（模板快速生成）")
    template_name = st.selectbox("选择模板", list_templates())
    template = get_template(template_name)

    with st.form("create_form"):
        title = st.text_input("问卷标题", value=template["title"])
        description = st.text_area("问卷简介", value=template["description"])
        st.markdown("### 题目轻量编辑")
        edited = []
        for i, q in enumerate(template["questions"]):
            c1, c2 = st.columns([4, 1])
            q_title = c1.text_input(f"Q{i+1}", value=q["title"], key=f"qt_{i}")
            required = c2.checkbox("必填", value=q.get("required", True), key=f"qr_{i}")
            nq = q.copy()
            nq["title"] = q_title
            nq["required"] = required
            edited.append(nq)

        submitted = st.form_submit_button("创建问卷")

    if submitted:
        form_id = uuid.uuid4().hex[:10]
        db.create_form(form_id, title, description, template_name, edited)
        st.success(f"创建成功！问卷ID：{form_id}")
        st.code(f"填写链接参数：?page=填写问卷&form_id={form_id}")
