from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import pandas as pd


random.seed(42)
np.random.seed(42)


def main() -> None:
    n = 120
    depts = ["销售", "运营", "技术", "人力", "财务"]
    posts = ["专员", "主管", "经理"]
    levels = ["P", "M", "D"]
    trainers = ["张老师", "李老师", "王老师"]
    data = []
    for i in range(n):
        nps = int(np.clip(np.random.normal(8, 1.8), 0, 10))
        row = {
            "受访者ID": f"E{i:04d}",
            "部门": random.choice(depts),
            "岗位": random.choice(posts),
            "级别": random.choice(levels),
            "地区": random.choice(["华东", "华南", "华北", "西南"]),
            "批次": random.choice(["第1期", "第2期", "第3期"]),
            "讲师": random.choice(trainers),
            "课程内容满意度": int(np.clip(np.random.normal(4.1, 0.7), 1, 5)),
            "讲师表现满意度": int(np.clip(np.random.normal(4.3, 0.6), 1, 5)),
            "您推荐本课程给同事的可能性": nps,
            "培训后30天内行动意愿": random.choice(["非常愿意", "愿意", "一般", "不太愿意"]),
            "开放反馈": random.choice([
                "案例很实用，希望增加更多行业标杆拆解",
                "节奏稍快，练习时间不足",
                "讲师表达清晰，互动很好",
                "内容不错，但与我们业务结合还可以更深入",
                "建议增加训后作业点评和跟踪",
            ]),
        }
        data.append(row)
    df = pd.DataFrame(data)
    out = Path("sample_data")
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "sample_survey_wide.csv", index=False, encoding="utf-8-sig")
    long_df = df.melt(id_vars=["受访者ID", "部门", "岗位", "级别", "地区", "批次", "讲师"], var_name="题目", value_name="答案")
    long_df.to_csv(out / "sample_survey_long.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
