from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Question:
    id: str
    title: str
    qtype: str
    required: bool = True
    options: list[str] = field(default_factory=list)
    scale_min: int | None = None
    scale_max: int | None = None
    answer_key: Any = None
    score: float = 0.0


@dataclass
class Form:
    id: str
    title: str
    description: str
    template_name: str
    active: bool = True
    questions: list[Question] = field(default_factory=list)


DEFAULT_META_FIELDS = ["姓名", "工号", "手机号", "部门", "岗位", "级别", "地区", "批次", "讲师", "日期"]
