from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path("db/app.db")


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS forms (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                template_name TEXT,
                active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                form_id TEXT NOT NULL,
                qid TEXT NOT NULL,
                title TEXT NOT NULL,
                qtype TEXT NOT NULL,
                required INTEGER DEFAULT 1,
                config_json TEXT,
                question_order INTEGER,
                FOREIGN KEY(form_id) REFERENCES forms(id)
            );
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                form_id TEXT NOT NULL,
                respondent_id TEXT,
                anonymous INTEGER DEFAULT 1,
                meta_json TEXT,
                submitted_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                response_id INTEGER NOT NULL,
                qid TEXT NOT NULL,
                answer_json TEXT,
                FOREIGN KEY(response_id) REFERENCES responses(id)
            );
            """
        )


def create_form(form_id: str, title: str, description: str, template_name: str, questions: list[dict[str, Any]]) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO forms (id,title,description,template_name,active) VALUES (?,?,?,?,1)",
            (form_id, title, description, template_name),
        )
        for i, q in enumerate(questions):
            cfg = {k: v for k, v in q.items() if k not in {"id", "title", "qtype", "required"}}
            conn.execute(
                "INSERT INTO questions (form_id,qid,title,qtype,required,config_json,question_order) VALUES (?,?,?,?,?,?,?)",
                (form_id, q["id"], q["title"], q["qtype"], int(q.get("required", True)), json.dumps(cfg, ensure_ascii=False), i),
            )


def list_forms() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT f.*, COUNT(r.id) AS response_count
            FROM forms f
            LEFT JOIN responses r ON f.id=r.form_id
            GROUP BY f.id
            ORDER BY f.created_at DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_form(form_id: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    with get_conn() as conn:
        form = conn.execute("SELECT * FROM forms WHERE id=?", (form_id,)).fetchone()
        if not form:
            return None, []
        qs = conn.execute("SELECT * FROM questions WHERE form_id=? ORDER BY question_order", (form_id,)).fetchall()
    q_list = []
    for q in qs:
        obj = dict(q)
        obj.update(json.loads(obj["config_json"] or "{}"))
        q_list.append(obj)
    return dict(form), q_list


def set_form_active(form_id: str, active: bool) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE forms SET active=? WHERE id=?", (int(active), form_id))


def delete_form(form_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM answers WHERE response_id IN (SELECT id FROM responses WHERE form_id=?)", (form_id,))
        conn.execute("DELETE FROM responses WHERE form_id=?", (form_id,))
        conn.execute("DELETE FROM questions WHERE form_id=?", (form_id,))
        conn.execute("DELETE FROM forms WHERE id=?", (form_id,))


def save_response(form_id: str, respondent_id: str | None, anonymous: bool, meta: dict[str, Any], answers: dict[str, Any]) -> None:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO responses (form_id,respondent_id,anonymous,meta_json) VALUES (?,?,?,?)",
            (form_id, respondent_id, int(anonymous), json.dumps(meta, ensure_ascii=False)),
        )
        rid = cur.lastrowid
        for qid, val in answers.items():
            conn.execute(
                "INSERT INTO answers (response_id,qid,answer_json) VALUES (?,?,?)",
                (rid, qid, json.dumps(val, ensure_ascii=False)),
            )


def export_form_data(form_id: str):
    import pandas as pd

    with get_conn() as conn:
        resp = conn.execute("SELECT * FROM responses WHERE form_id=?", (form_id,)).fetchall()
        ans = conn.execute(
            "SELECT a.*, r.id as response_id FROM answers a JOIN responses r ON a.response_id=r.id WHERE r.form_id=?",
            (form_id,),
        ).fetchall()
    if not resp:
        return pd.DataFrame()
    base_rows = []
    for r in resp:
        d = dict(r)
        d.update(json.loads(d.pop("meta_json") or "{}"))
        base_rows.append(d)
    df = pd.DataFrame(base_rows).rename(columns={"id": "response_id"})
    ans_df = pd.DataFrame([dict(a) for a in ans])
    if ans_df.empty:
        return df
    ans_df["answer"] = ans_df["answer_json"].apply(lambda x: json.loads(x) if x else None)
    wide = ans_df.pivot_table(index="response_id", columns="qid", values="answer", aggfunc="first").reset_index()
    out = df.merge(wide, on="response_id", how="left")
    return out
