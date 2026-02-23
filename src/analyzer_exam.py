from __future__ import annotations

import pandas as pd


def score_exam(df: pd.DataFrame, question_defs: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    result = df.copy()
    detail = []
    total = 0.0
    for q in question_defs:
        qid = q.get("qid") or q.get("id")
        if qid not in result.columns:
            continue
        score = float(q.get("score", 0))
        total += score
        key = q.get("answer_key")
        qtype = q.get("qtype", "")

        def _correct(v):
            if key is None:
                return None
            if qtype == "exam_multi":
                if isinstance(v, list):
                    return set(v) == set(key)
                if isinstance(v, str):
                    vv = [x.strip() for x in v.split(",") if x.strip()]
                    return set(vv) == set(key)
                return False
            return str(v) == str(key)

        correct_col = f"{qid}_正确"
        score_col = f"{qid}_得分"
        result[correct_col] = result[qid].apply(_correct)
        result[score_col] = result[correct_col].map({True: score, False: 0})
        detail.append({"题目": q.get("title", qid), "满分": score, "正确率": result[correct_col].mean(skipna=True)})

    score_cols = [c for c in result.columns if c.endswith("_得分")]
    if score_cols:
        result["考试总分"] = result[score_cols].sum(axis=1)
        pass_line = total * 0.6 if total else 60
        result["是否及格"] = result["考试总分"] >= pass_line
    return result, pd.DataFrame(detail)
