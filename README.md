# 企业培训问卷+数据分析一体化应用（本地版）

这是一个面向企业培训机构的中文问卷与数据分析系统（Streamlit + SQLite），支持：
- 模板建问卷、发填写链接、收集回收
- 兼容外部 Excel/CSV 数据导入（宽表/长表自动识别）
- 自动统计、NPS、分组对比、考试分析、开放题洞察
- 一键导出 `report.xlsx`（给领导看的交付版）

---

## 一键上手（小白版）

## 1) 安装 Python
建议 Python 3.11 或更高版本。

## 2) 安装依赖
在项目根目录执行：

```bash
pip install -r requirements.txt
```

## 3) 生成示例数据（可选）

```bash
python sample_data/generate_sample_data.py
```

会生成：
- `sample_data/sample_survey_wide.csv`
- `sample_data/sample_survey_long.csv`

## 4) 启动系统

```bash
streamlit run app.py
```

浏览器打开后即可使用中文界面。

---

## 功能导航
- **首页**：操作说明
- **新建问卷**：选择模板并轻量编辑
- **问卷列表**：复制填写链接、导出、停用/删除
- **填写问卷**：学员提交答案
- **数据分析**：系统内数据或外部文件分析，一键生成报告
- **下载中心**：下载报告

---

## 报告内容（report.xlsx）
1. 概览与结论
2. 样本画像
3. 题目统计
4. 分组对比
5. 考试分析
6. 开放题洞察
7. 原始数据

---

## 目录结构

```text
.
├── app.py
├── requirements.txt
├── README.md
├── db/
│   └── app.db                  # 运行后自动生成
├── sample_data/
│   ├── generate_sample_data.py
│   ├── sample_survey_wide.csv  # 运行生成脚本后出现
│   ├── sample_survey_long.csv  # 运行生成脚本后出现
│   └── report.xlsx             # 生成报告后出现
└── src/
    ├── __init__.py
    ├── db.py
    ├── importer.py
    ├── profiler.py
    ├── analyzer.py
    ├── analyzer_exam.py
    ├── text_insights.py
    ├── charts.py
    ├── report_writer.py
    └── forms/
        ├── __init__.py
        ├── models.py
        ├── templates.py
        ├── builder.py
        └── collector.py
```

---

## 说明
- 本版本强调 **本地可跑、中文界面、容错友好、模板化交付**。
- PDF 导出暂未实现，但已预留报告生成模块（后续可扩展）。
