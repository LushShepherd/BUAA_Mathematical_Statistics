from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DATE_TEXT = "2026-06-16"
LATIN_FONT = "Calibri"
EAST_ASIA_FONT = "Microsoft YaHei"
BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(85, 85, 85)
LIGHT_GRAY = "F2F4F7"
TABLE_WIDTH_DXA = 9360


def set_run_font(run, size=11, bold=False, italic=False, color=None):
    run.font.name = LATIN_FONT
    run._element.rPr.rFonts.set(qn("w:ascii"), LATIN_FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), LATIN_FONT)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), EAST_ASIA_FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_paragraph_spacing(paragraph, before=0, after=6, line=1.10):
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line


def set_style_font(style, size=11, color=None, bold=False):
    style.font.name = LATIN_FONT
    style._element.rPr.rFonts.set(qn("w:ascii"), LATIN_FONT)
    style._element.rPr.rFonts.set(qn("w:hAnsi"), LATIN_FONT)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), EAST_ASIA_FONT)
    style.font.size = Pt(size)
    style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color


def prepare_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    set_style_font(styles["Normal"], 11)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.10

    set_style_font(styles["Heading 1"], 16, BLUE, True)
    styles["Heading 1"].paragraph_format.space_before = Pt(16)
    styles["Heading 1"].paragraph_format.space_after = Pt(8)
    styles["Heading 1"].paragraph_format.line_spacing = 1.10

    set_style_font(styles["Heading 2"], 13, BLUE, True)
    styles["Heading 2"].paragraph_format.space_before = Pt(12)
    styles["Heading 2"].paragraph_format.space_after = Pt(6)
    styles["Heading 2"].paragraph_format.line_spacing = 1.10

    set_style_font(styles["Heading 3"], 12, DARK_BLUE, True)
    styles["Heading 3"].paragraph_format.space_before = Pt(8)
    styles["Heading 3"].paragraph_format.space_after = Pt(4)
    styles["Heading 3"].paragraph_format.line_spacing = 1.10
    return doc


def add_text(doc, text, size=11, bold=False, italic=False, color=None,
             align=None, before=0, after=6):
    p = doc.add_paragraph()
    set_paragraph_spacing(p, before=before, after=after)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_title_block(doc, title, subtitle, language, method):
    add_text(doc, "数理统计 II 大作业报告", size=12, bold=True, color=MUTED, after=8)
    add_text(doc, title, size=22, bold=True, color=RGBColor(0, 0, 0), after=4)
    add_text(doc, subtitle, size=12, color=MUTED, after=14)
    rows = [
        ("学生姓名", "________"),
        ("学号", "________"),
        ("日期", DATE_TEXT),
        ("实现语言", language),
        ("统计方法", method),
        ("数据来源", "UCI Machine Learning Repository: Airfoil Self-Noise"),
    ]
    for label, value in rows:
        p = doc.add_paragraph()
        set_paragraph_spacing(p, before=0, after=2)
        r1 = p.add_run(f"{label}: ")
        set_run_font(r1, bold=True)
        r2 = p.add_run(value)
        set_run_font(r2)
    add_horizontal_rule(doc, color="D9DEE7")


def add_horizontal_rule(doc, color="D9DEE7"):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(12)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    for run in p.runs:
        size = 16 if level == 1 else 13 if level == 2 else 12
        color = BLUE if level in (1, 2) else DARK_BLUE
        set_run_font(run, size=size, bold=True, color=color)
    return p


def set_cell_text(cell, text, bold=False, color=None, size=10.5, align=None):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    paragraph = cell.paragraphs[0]
    paragraph.text = ""
    set_paragraph_spacing(paragraph, before=0, after=0, line=1.10)
    if align is not None:
        paragraph.alignment = align
    run = paragraph.add_run(str(text))
    set_run_font(run, size=size, bold=bold, color=color)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_ind.set(qn("w:w"), "120")

    grid = table._tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        table._tbl.insert(0, grid)
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            width = widths_dxa[idx]
            cell.width = Inches(width / 1440)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(width))
            set_cell_margins(cell)


def add_table(doc, headers, rows, widths_dxa=None, numeric_cols=None):
    numeric_cols = set(numeric_cols or [])
    if widths_dxa is None:
        base = TABLE_WIDTH_DXA // len(headers)
        widths_dxa = [base] * len(headers)
        widths_dxa[-1] += TABLE_WIDTH_DXA - sum(widths_dxa)

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths_dxa)
    for j, header in enumerate(headers):
        shade_cell(table.rows[0].cells[j], LIGHT_GRAY)
        set_cell_text(table.rows[0].cells[j], header, bold=True, size=10.5,
                      align=WD_ALIGN_PARAGRAPH.CENTER)

    for row in rows:
        cells = table.add_row().cells
        for j, value in enumerate(row):
            align = WD_ALIGN_PARAGRAPH.CENTER if j in numeric_cols else WD_ALIGN_PARAGRAPH.LEFT
            set_cell_text(cells[j], value, size=10.5, align=align)
        set_table_geometry(table, widths_dxa)

    p = doc.add_paragraph()
    set_paragraph_spacing(p, before=0, after=8)
    return table


def add_header_footer(doc, left, right):
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.text = ""
    set_paragraph_spacing(header, before=0, after=0)
    run = header.add_run(left)
    set_run_font(run, size=9, color=MUTED)
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT

    footer = section.footer.paragraphs[0]
    footer.text = ""
    set_paragraph_spacing(footer, before=0, after=0)
    run = footer.add_run(right)
    set_run_font(run, size=9, color=MUTED)
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def fmt(value, digits=4):
    if isinstance(value, str):
        return value
    return f"{float(value):.{digits}f}"


def build_lasso_report():
    project = ROOT / "大作业1_Lasso回归_Python"
    metrics = pd.read_csv(project / "results" / "metrics_lasso.csv")
    coefs = pd.read_csv(project / "results" / "coefficients_lasso.csv")
    cv = pd.read_csv(project / "results" / "cv_lasso.csv")
    data = pd.read_csv(project / "data" / "airfoil_lasso.csv")

    doc = prepare_document()
    add_header_footer(doc, "数理统计 II 大作业 1", "Lasso 回归 | Python")
    add_title_block(
        doc,
        "大作业 1：Lasso 回归在翼型自噪声声压预测中的应用",
        "基于 NASA/UCI Airfoil Self-Noise 数据集的可复现实验",
        "Python",
        "Lasso 回归",
    )

    add_heading(doc, "1. 研究背景与问题定义")
    add_text(doc, "翼型自噪声是航空器、风扇叶片和风力机叶片设计中的重要声学指标。"
                  "本报告将风洞实验中的频率、攻角、弦长、来流速度和吸力面位移厚度作为解释变量，"
                  "以缩放声压级作为响应变量，建立具有变量选择能力的 Lasso 回归模型。")
    add_text(doc, "分析目标是：在可解释的线性模型框架下预测声压级，并观察 L1 惩罚对变量系数的压缩效果。")

    add_heading(doc, "2. 数据说明")
    desc_rows = [
        ("样本量", f"{len(data)}"),
        ("输入变量数", "5"),
        ("输出变量", "scaled_sound_pressure_db, 单位 dB"),
        ("缺失值", "无"),
        ("数据场景", "NACA 0012 翼型在不同风洞条件下的气动与声学测量"),
    ]
    add_table(doc, ["项目", "说明"], desc_rows, widths_dxa=[2400, 6960])
    feature_rows = [
        ("frequency_hz", "频率", "Hz"),
        ("attack_angle_deg", "攻角", "degree"),
        ("chord_length_m", "弦长", "m"),
        ("free_stream_velocity_ms", "自由来流速度", "m/s"),
        ("suction_side_displacement_thickness_m", "吸力面位移厚度", "m"),
        ("scaled_sound_pressure_db", "缩放声压级", "dB"),
    ]
    add_table(doc, ["变量名", "含义", "单位"], feature_rows, widths_dxa=[3600, 3960, 1800])
    add_text(doc, "数据引用：Brooks, T., Pope, D., & Marcolini, M. (1989). Airfoil Self-Noise [Dataset]. "
                  "UCI Machine Learning Repository. https://doi.org/10.24432/C5VW2C.",
             size=9.5, color=MUTED)

    add_heading(doc, "3. 方法原理")
    add_text(doc, "Lasso 回归在普通最小二乘的平方误差损失上加入 L1 惩罚，本文使用的目标函数为：")
    add_text(doc, "minimize (1 / 2n) * ||y - beta0 - X beta||_2^2 + lambda * sum_j |beta_j|",
             italic=True)
    add_text(doc, "L1 惩罚会把部分系数压缩到 0，从而实现变量筛选。实验中所有输入变量在训练集上标准化，"
                  "并用坐标下降法迭代求解。每个候选 lambda 在训练集内部做 5 折交叉验证，"
                  "以平均 RMSE 最小作为选择准则。")

    add_heading(doc, "4. 实验设计")
    best = cv.sort_values(["cv_rmse_mean", "alpha"]).iloc[0]
    design_rows = [
        ("训练/测试划分", "80% / 20%"),
        ("随机种子", "20260616"),
        ("交叉验证", "训练集内部 5 折"),
        ("候选 lambda", "0.001 到 2.5 的几何网格，共 45 个"),
        ("最终 lambda", fmt(best["alpha"], 6)),
        ("评价指标", "RMSE, MAE, R2"),
    ]
    add_table(doc, ["设置", "取值"], design_rows, widths_dxa=[2600, 6760])

    add_heading(doc, "5. 结果与分析")
    metric_rows = []
    for _, row in metrics.iterrows():
        metric_rows.append([
            row["split"],
            fmt(row["rmse"]),
            fmt(row["mae"]),
            fmt(row["r2"]),
            fmt(row["alpha"], 6),
        ])
    add_table(doc, ["数据集", "RMSE", "MAE", "R2", "lambda"],
              metric_rows, widths_dxa=[1700, 1700, 1700, 1700, 2560],
              numeric_cols={1, 2, 3, 4})

    coef_rows = []
    for _, row in coefs.iterrows():
        coef_rows.append([
            row["feature"],
            fmt(row["coefficient_standardized"]),
            fmt(row["coefficient_original_scale"]),
            "是" if bool(row["selected_by_lasso"]) else "否",
        ])
    add_table(doc, ["变量", "标准化系数", "原尺度系数", "保留"],
              coef_rows, widths_dxa=[4200, 1900, 2100, 1160],
              numeric_cols={1, 2, 3})

    add_text(doc, "测试集 RMSE 约为 4.98 dB，说明线性 Lasso 能捕捉相当一部分声压变化，"
                  "但数据中仍存在非线性气动声学关系。标准化系数显示频率、弦长、攻角和位移厚度与声压级呈负相关，"
                  "来流速度呈正相关。该结论是给定数据和线性模型下的统计相关解释，不应直接解释为严格因果关系。")

    add_heading(doc, "6. 结论与复现说明")
    add_text(doc, "本实验完成了从公开航空声学数据到 Lasso 回归建模、交叉验证选参和测试集评价的完整流程。"
                  "模型保留了 5 个输入变量，说明在当前 lambda 下各变量仍对预测有贡献。")
    add_text(doc, "复现方式：进入 `大作业1_Lasso回归_Python` 目录，执行 `python src/run_lasso_airfoil.py`。"
                  "脚本会读取 `data/airfoil_lasso.csv`，并重写 `results` 目录下的结果 CSV。")

    output = project / "report" / "大作业1_Lasso回归报告.docx"
    doc.save(output)
    return output


def build_logistic_report():
    project = ROOT / "大作业2_Logistic回归_Matlab"
    metrics = pd.read_csv(project / "results" / "metrics_logistic.csv")
    coefs = pd.read_csv(project / "results" / "coefficients_logistic.csv")
    data = pd.read_csv(project / "data" / "airfoil_logistic.csv")

    doc = prepare_document()
    add_header_footer(doc, "数理统计 II 大作业 2", "Logistic 回归 | Matlab")
    add_title_block(
        doc,
        "大作业 2：Logistic 回归在翼型高噪声状态识别中的应用",
        "基于 NASA/UCI Airfoil Self-Noise 数据集的二分类建模",
        "Matlab",
        "Logistic 回归",
    )

    add_heading(doc, "1. 研究背景与问题定义")
    add_text(doc, "在工程设计中，除了预测连续声压级，也常需要判断某个工况是否进入高噪声状态。"
                  "本文把声压级不低于 125 dB 的样本标记为高噪声，使用 Logistic 回归建立二分类模型，"
                  "用于估计不同翼型工况下出现高噪声的概率。")

    add_heading(doc, "2. 数据与标签构造")
    pos_rate = data["high_noise"].mean()
    rows = [
        ("样本量", f"{len(data)}"),
        ("输入变量数", "5"),
        ("分类标签", "high_noise = 1 if scaled_sound_pressure_db >= 125"),
        ("正类比例", f"{pos_rate:.4f}"),
        ("缺失值", "无"),
    ]
    add_table(doc, ["项目", "说明"], rows, widths_dxa=[2600, 6760])
    add_text(doc, "采用 125 dB 作为阈值后，正负类比例较为均衡，有利于用 accuracy、recall、AUC 等指标进行综合评价。")
    add_text(doc, "数据引用：Brooks, T., Pope, D., & Marcolini, M. (1989). Airfoil Self-Noise [Dataset]. "
                  "UCI Machine Learning Repository. https://doi.org/10.24432/C5VW2C.",
             size=9.5, color=MUTED)

    add_heading(doc, "3. 方法原理")
    add_text(doc, "Logistic 回归假设高噪声概率满足：")
    add_text(doc, "P(y = 1 | x) = 1 / (1 + exp(-(beta0 + x beta)))",
             italic=True)
    add_text(doc, "模型通过最小化二分类交叉熵估计参数。为提高数值稳定性，源码中对非截距项加入很小的 L2 项，"
                  "lambda = 1e-4。参数估计使用 Newton/IRLS 迭代，收敛阈值为 1e-8。")

    add_heading(doc, "4. 实验设计")
    design_rows = [
        ("训练/测试划分", "80% / 20%"),
        ("随机种子", "20260616"),
        ("输入处理", "仅使用训练集均值和标准差进行标准化"),
        ("分类阈值", "预测概率 >= 0.5 判为高噪声"),
        ("评价指标", "accuracy, precision, recall, specificity, F1, AUC"),
    ]
    add_table(doc, ["设置", "取值"], design_rows, widths_dxa=[2600, 6760])

    add_heading(doc, "5. 结果与分析")
    metric_rows = []
    for _, row in metrics.iterrows():
        metric_rows.append([
            row["split"],
            fmt(row["accuracy"]),
            fmt(row["precision"]),
            fmt(row["recall"]),
            fmt(row["specificity"]),
            fmt(row["f1"]),
            fmt(row["auc"]),
        ])
    add_table(doc, ["数据集", "Accuracy", "Precision", "Recall", "Specificity", "F1", "AUC"],
              metric_rows,
              widths_dxa=[1300, 1350, 1350, 1350, 1500, 1200, 1310],
              numeric_cols={1, 2, 3, 4, 5, 6})

    test = metrics[metrics["split"] == "test"].iloc[0]
    cm_rows = [
        ("实际高噪声", int(test["tp"]), int(test["fn"])),
        ("实际非高噪声", int(test["fp"]), int(test["tn"])),
    ]
    add_table(doc, ["测试集混淆矩阵", "预测高噪声", "预测非高噪声"],
              cm_rows, widths_dxa=[3200, 3000, 3160], numeric_cols={1, 2})

    coef_rows = []
    for _, row in coefs.iterrows():
        coef_rows.append([
            row["term"],
            fmt(row["coefficient_standardized"]),
            fmt(row["coefficient_original_scale"]),
        ])
    add_table(doc, ["变量", "标准化系数", "原尺度系数"],
              coef_rows, widths_dxa=[5000, 2200, 2160], numeric_cols={1, 2})

    add_text(doc, "测试集 accuracy 约为 0.734，AUC 约为 0.836，说明 Logistic 回归对高噪声状态具有较好的排序识别能力。"
                  "标准化系数中，来流速度为正，表明在其他变量保持相同的线性模型条件下，速度提高会增加高噪声概率；"
                  "频率、攻角、弦长和位移厚度为负，反映出该数据集内高噪声区域的统计分布特征。")

    add_heading(doc, "6. 结论与复现说明")
    add_text(doc, "本实验把连续声压级转化为工程上更直接的高噪声识别任务，并用 Matlab 从零实现 Logistic 回归训练、"
                  "预测和指标计算。结果显示，简单线性分类模型已经能提供可解释且稳定的分类基线。")
    add_text(doc, "复现方式：进入 `大作业2_Logistic回归_Matlab` 目录，在 Matlab 中执行 "
                  "`run('src/run_logistic_airfoil.m')`。脚本会读取 `data/airfoil_logistic.csv`，"
                  "并重写 `results` 目录下的结果 CSV。")

    output = project / "report" / "大作业2_Logistic回归报告.docx"
    doc.save(output)
    return output


def main():
    outputs = [build_lasso_report(), build_logistic_report()]
    for output in outputs:
        print(output)


if __name__ == "__main__":
    main()
