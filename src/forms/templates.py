from __future__ import annotations

from copy import deepcopy


TEMPLATES: dict[str, dict] = {
    "训前调研模板": {
        "title": "训前调研问卷",
        "description": "用于了解学员现状、痛点与期望。",
        "questions": [
            {"id": "q1", "title": "您对本次培训主题熟悉度", "qtype": "scale", "scale_min": 1, "scale_max": 5, "required": True},
            {"id": "q2", "title": "当前工作中最痛的挑战", "qtype": "text", "required": True},
            {"id": "q3", "title": "最希望提升的能力", "qtype": "multi", "options": ["沟通", "管理", "销售", "目标拆解", "跨部门协作"], "required": True},
            {"id": "q4", "title": "本次培训预期效果", "qtype": "text", "required": False},
        ],
    },
    "需求诊断模板": {
        "title": "培训需求诊断问卷",
        "description": "诊断能力差距与组织问题优先级。",
        "questions": [
            {"id": "q1", "title": "能力差距-领导力", "qtype": "scale", "scale_min": 1, "scale_max": 7, "required": True},
            {"id": "q2", "title": "能力差距-沟通协作", "qtype": "scale", "scale_min": 1, "scale_max": 7, "required": True},
            {"id": "q3", "title": "组织原因（可多选）", "qtype": "multi", "options": ["流程不清", "激励不足", "资源不足", "跨部门协作低", "目标不一致"], "required": True},
            {"id": "q4", "title": "请描述最关键问题", "qtype": "text", "required": True},
        ],
    },
    "训后评估模板": {
        "title": "训后评估问卷",
        "description": "用于评估满意度、NPS与迁移意愿。",
        "questions": [
            {"id": "q1", "title": "课程内容满意度", "qtype": "scale", "scale_min": 1, "scale_max": 5, "required": True},
            {"id": "q2", "title": "讲师表现满意度", "qtype": "scale", "scale_min": 1, "scale_max": 5, "required": True},
            {"id": "q3", "title": "您推荐本课程给同事的可能性", "qtype": "nps", "scale_min": 0, "scale_max": 10, "required": True},
            {"id": "q4", "title": "培训后30天内行动意愿", "qtype": "single", "options": ["非常愿意", "愿意", "一般", "不太愿意"], "required": True},
            {"id": "q5", "title": "请写下您的行动计划", "qtype": "text", "required": False},
        ],
    },
    "考试模板": {
        "title": "训后考试",
        "description": "用于客观考试评分。",
        "questions": [
            {"id": "q1", "title": "领导力的核心是？", "qtype": "exam_single", "options": ["控制", "影响", "命令", "服从"], "answer_key": "影响", "score": 20, "required": True},
            {"id": "q2", "title": "沟通三要素包括", "qtype": "exam_multi", "options": ["倾听", "表达", "反馈", "推诿"], "answer_key": ["倾听", "表达", "反馈"], "score": 30, "required": True},
            {"id": "q3", "title": "SMART目标中M代表可衡量", "qtype": "exam_judge", "options": ["正确", "错误"], "answer_key": "正确", "score": 20, "required": True},
            {"id": "q4", "title": "请填写绩效改进的首要动作", "qtype": "exam_text", "answer_key": None, "score": 30, "required": False},
        ],
    },
}


def list_templates() -> list[str]:
    return list(TEMPLATES.keys())


def get_template(name: str) -> dict:
    return deepcopy(TEMPLATES[name])
