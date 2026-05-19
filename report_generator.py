import os
from datetime import datetime
from typing import Dict, Any

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def generate_markdown(result: Dict[str, Any]) -> str:
    impact = result.get("impact", {})
    score = impact.get("score", "N/A")
    reason = impact.get("reason", "无")
    affected = impact.get("affected_people", "未知")
    spread = impact.get("spread_potential", "未知")
    precedent = impact.get("has_precedent", "未知")

    score_bar = "🔥" * min(int(score) if isinstance(score, (int, float)) else 5, 10)

    md = f"""# 投稿分析报告

## 基本信息

| 项目 | 内容 |
|------|------|
| **事件标题** | {result.get('title', '未知')} |
| **事件类型** | {result.get('category', '未知')} |
| **分析时间** | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |

## 核心摘要

{result.get('summary', '无摘要')}

## 影响评估

| 评估维度 | 结果 |
|----------|------|
| **热度评分** | {score}/10 {score_bar} |
| **影响人数** | {affected} |
| **传播潜力** | {spread} |
| **类似先例** | {precedent} |

### 评估理由

{reason}
"""
    return md


def export_txt(result: Dict[str, Any], filepath: str) -> str:
    md_content = generate_markdown(result)
    text_content = md_content.replace("# ", "").replace("## ", "").replace("**", "").replace("|", " ")
    lines = [line.strip() for line in text_content.split("\n") if line.strip()]
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return filepath


def export_word(result: Dict[str, Any], filepath: str) -> str:
    doc = Document()
    impact = result.get("impact", {})
    score = impact.get("score", "N/A")

    title = doc.add_heading("投稿分析报告", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("基本信息", level=1)
    table = doc.add_table(rows=3, cols=2, style="Table Grid")
    cells = [
        ("事件标题", result.get("title", "未知")),
        ("事件类型", result.get("category", "未知")),
        ("分析时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    ]
    for i, (key, val) in enumerate(cells):
        table.rows[i].cells[0].text = key
        table.rows[i].cells[1].text = val
        for cell in table.rows[i].cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(11)

    doc.add_heading("核心摘要", level=1)
    p = doc.add_paragraph(result.get("summary", "无摘要"))
    for run in p.runs:
        run.font.size = Pt(11)

    doc.add_heading("影响评估", level=1)
    assess_table = doc.add_table(rows=4, cols=2, style="Table Grid")
    assess_cells = [
        ("热度评分", f"{score}/10"),
        ("影响人数", impact.get("affected_people", "未知")),
        ("传播潜力", impact.get("spread_potential", "未知")),
        ("类似先例", impact.get("has_precedent", "未知")),
    ]
    for i, (key, val) in enumerate(assess_cells):
        assess_table.rows[i].cells[0].text = key
        assess_table.rows[i].cells[1].text = val

    doc.add_heading("评估理由", level=1)
    p = doc.add_paragraph(impact.get("reason", "无"))
    for run in p.runs:
        run.font.size = Pt(11)

    doc.save(filepath)
    return filepath


def get_export_dir() -> str:
    export_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
    os.makedirs(export_dir, exist_ok=True)
    return export_dir


def export_report(result: Dict[str, Any], fmt: str = "txt") -> str:
    export_dir = get_export_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = result.get("title", "report")[:20].replace(" ", "_")

    if fmt == "word":
        filepath = os.path.join(export_dir, f"{safe_title}_{timestamp}.docx")
        return export_word(result, filepath)
    else:
        filepath = os.path.join(export_dir, f"{safe_title}_{timestamp}.txt")
        return export_txt(result, filepath)
