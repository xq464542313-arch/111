from __future__ import annotations

import re
from collections import Counter

import jieba
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

STOPWORDS = {"我们", "你们", "这个", "那个", "以及", "可以", "需要", "希望", "课程", "培训", "老师", "学员", "一个", "一下"}
POS_WORDS = {"好", "满意", "提升", "收获", "清晰", "实用", "喜欢", "推荐"}
NEG_WORDS = {"差", "不好", "混乱", "枯燥", "太快", "太慢", "不足", "问题", "不满意"}


PHONE = re.compile(r"1\d{10}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
NAME = re.compile(r"[\u4e00-\u9fa5]{2,3}(老师|经理|总)?")


def mask_text(text: str) -> str:
    text = PHONE.sub("[手机号已脱敏]", text)
    text = EMAIL.sub("[邮箱已脱敏]", text)
    return NAME.sub(lambda m: "[姓名]" if len(m.group(0)) <= 3 else m.group(0), text)


def tokenize(text: str) -> list[str]:
    return [w for w in jieba.lcut(text) if len(w) > 1 and w not in STOPWORDS]


def analyze_open_text(series: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    clean = series.dropna().astype(str).map(mask_text)
    if clean.empty:
        return pd.DataFrame(), pd.DataFrame()
    tokens = [tokenize(t) for t in clean]
    freq = Counter([w for row in tokens for w in row]).most_common(20)
    freq_df = pd.DataFrame(freq, columns=["词", "频次"])

    k = max(3, min(8, int(np.sqrt(len(clean))) or 3))
    vec = TfidfVectorizer(tokenizer=tokenize)
    X = vec.fit_transform(clean)
    if X.shape[0] < k:
        k = max(1, X.shape[0])
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(X)
    words = np.array(vec.get_feature_names_out())

    themes = []
    for i in range(k):
        idx = np.where(labels == i)[0]
        centroid = model.cluster_centers_[i]
        top_words = words[np.argsort(centroid)[-6:]][::-1]
        samples = clean.iloc[idx[:5]].tolist()
        senti = []
        for s in samples:
            p = sum(w in s for w in POS_WORDS)
            n = sum(w in s for w in NEG_WORDS)
            senti.append("正向" if p > n else "负向" if n > p else "中性")
        themes.append(
            {
                "主题": f"主题{i+1}",
                "关键词": "、".join(top_words[:4]),
                "代表原话": " | ".join(samples[:3]),
                "情绪": Counter(senti).most_common(1)[0][0] if senti else "中性",
            }
        )
    return freq_df, pd.DataFrame(themes)
