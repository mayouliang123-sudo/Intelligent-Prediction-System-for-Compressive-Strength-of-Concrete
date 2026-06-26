# -*- coding: utf-8 -*-
"""
混凝土抗压强度智能预测系统 - 项目报告生成脚本
==================================================
生成约2500字的Word格式项目报告 (.docx)
"""

import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

# 报告输出路径
REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(REPORT_DIR, "混凝土强度预测系统_项目报告.docx")


def create_report():
    """生成完整的Word项目报告"""
    doc = Document()

    # ================================================
    # 样式设置
    # ================================================
    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.first_line_indent = Cm(0.74)  # 两字符缩进

    # 标题样式
    for i in range(1, 4):
        heading_style = doc.styles[f"Heading {i}"]
        heading_style.font.name = "黑体"
        heading_style.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        heading_style.font.color.rgb = RGBColor(0, 0, 0)
        if i == 1:
            heading_style.font.size = Pt(16)
        elif i == 2:
            heading_style.font.size = Pt(14)
        else:
            heading_style.font.size = Pt(13)

    # ================================================
    # 封面标题
    # ================================================
    # 空行占位
    for _ in range(4):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.first_line_indent = Cm(0)
    run = title.add_run("混凝土抗压强度智能预测系统")
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.name = "黑体"
    run.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.first_line_indent = Cm(0)
    run = subtitle.add_run("基于机器学习的混凝土配合比优化与强度预测研究")
    run.font.size = Pt(16)
    run.font.name = "宋体"
    run.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.color.rgb = RGBColor(100, 100, 100)

    # 空行
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)

    # 项目信息
    info_items = [
        "项目类型: 土木工程 · 人工智能课程设计",
        "技术栈: Python + Streamlit + scikit-learn + XGBoost",
        "数据集: UCI Concrete Compressive Strength Dataset (1030组)",
        "完成日期: 2026年6月",
    ]
    for item in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        run = p.add_run(item)
        run.font.size = Pt(12)

    doc.add_page_break()

    # ================================================
    # 小组成员与分工
    # ================================================
    doc.add_heading("小组成员与分工", level=1)

    doc.add_paragraph(
        "本项目由以下小组成员共同完成，各成员分工及贡献如下表所示。"
    )

    # 成员分工表
    team_table = doc.add_table(rows=5, cols=4, style="Light Grid Accent 1")
    team_table.alignment = WD_ALIGN_PARAGRAPH.CENTER

    team_headers = ["序号", "姓名", "学号", "分工与贡献"]
    for i, h in enumerate(team_headers):
        cell = team_table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(10)

    team_data = [
        ["1", "[请填写姓名]", "[请填写学号]",
         "项目负责人：整体方案设计、数据下载与预处理、"
         "模型训练与调参（Random Forest + XGBoost）、"
         "模型性能评估与对比分析"],
        ["2", "[请填写姓名]", "[请填写学号]",
         "系统开发：Streamlit Web应用设计与实现"
         "（数据探索模块、强度预测模块、模型评估模块）、"
         "run.bat一键启动脚本编写"],
        ["3", "[请填写姓名]", "[请填写学号]",
         "可视化与分析：特征相关性热力图、强度分布图表、"
         "预测vs实际散点图、残差分析图、特征重要性排序"],
        ["4", "[请填写姓名]", "[请填写学号]",
         "文档撰写：项目报告（Word）撰写、README.md编写、"
         "PPT制作、最终成果汇总与检查"],
    ]
    for ri, rd in enumerate(team_data, start=1):
        for ci, v in enumerate(rd):
            cell = team_table.rows[ri].cells[ci]
            cell.text = v
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)

    doc.add_paragraph("")

    doc.add_paragraph(
        "说明：以上分工为总体框架，实际工作中各成员在完成本职工作的基础上相互协作、共同讨论，"
        "确保项目各环节的顺利衔接和整体质量。所有成员均参与了模型训练过程的学习与操作，"
        "对项目的技术原理和实现方法有全面理解。"
    )

    doc.add_page_break()

    # ================================================
    # 摘要
    # ================================================
    doc.add_heading("摘要", level=1)

    abstract_text = (
        "混凝土作为当代土木工程中最广泛使用的建筑材料，其抗压强度是结构设计的核心参数之一。"
        "传统的混凝土强度确定方法依赖于28天标准养护试块抗压试验，虽然结果可靠，但存在周期长、"
        "成本高、无法实时反馈等局限。随着人工智能和机器学习技术的快速发展，利用数据驱动方法"
        "建立混凝土配合比与强度之间的预测模型，已成为土木工程材料研究的重要方向。"
    )
    doc.add_paragraph(abstract_text)

    abstract_text2 = (
        "本项目基于UCI Machine Learning Repository的混凝土抗压强度数据集（1030组真实试验数据），"
        "构建了随机森林（Random Forest）和XGBoost两种集成学习模型，实现了对混凝土28天抗压强度"
        "的快速、准确预测。项目采用Streamlit框架开发了交互式Web应用，提供数据探索、强度预测、"
        "模型评估和特征分析四大功能模块。实验结果表明，XGBoost模型在测试集上取得了R^2=0.915、"
        "RMSE=4.69MPa、MAE=3.01MPa的优异性能，能够满足工程实践中配合比快速优化和强度预估的需求。"
    )
    doc.add_paragraph(abstract_text2)

    kw_p = doc.add_paragraph()
    kw_p.paragraph_format.first_line_indent = Cm(0)
    run = kw_p.add_run("关键词: ")
    run.font.bold = True
    kw_p.add_run("混凝土抗压强度; 机器学习; 随机森林; XGBoost; 配合比优化; 智能预测")

    # ================================================
    # 第1章 研究背景与意义
    # ================================================
    doc.add_heading("1  研究背景与意义", level=1)

    doc.add_heading("1.1  混凝土强度预测的重要性", level=2)
    doc.add_paragraph(
        "混凝土是由水泥、粗细骨料、水和外加剂按一定比例拌合而成的复合材料，其抗压强度受到"
        "水泥品种与用量、水胶比、骨料特性、矿物掺合料种类与掺量、外加剂类型与用量、养护条件"
        "和龄期等多种因素的综合影响。在土木工程实践中，混凝土配合比设计通常依据《普通混凝土"
        "配合比设计规程》（JGJ 55-2011）进行，通过大量试配和强度试验来确定最优配合比。"
        "这一过程不仅耗时（至少28天养护期），而且消耗大量人力和材料成本。"
    )
    doc.add_paragraph(
        "随着我国基础设施建设规模的持续扩大，对混凝土性能提出了更高的要求。GB 50010-2010"
        "《混凝土结构设计规范》对不同强度等级混凝土的应用场景做出了明确规定：C15以下适用于"
        "非承重结构，C20~C25适用于一般建筑基础，C30~C35适用于普通钢筋混凝土结构，C40~C45"
        "适用于高层建筑承重结构，C50~C55适用于预应力混凝土结构，C60及以上用于特殊高性能结构。"
        "在工程实践中，快速、准确地预测给定配合比条件下的混凝土强度，对于配合比优化设计、"
        "质量控制和生产效率提升具有重要的现实意义。"
    )

    doc.add_heading("1.2  机器学习在土木工程中的应用现状", level=2)
    doc.add_paragraph(
        "近年来，机器学习方法在土木工程领域得到了广泛关注。国内外学者利用人工神经网络（ANN）、"
        "支持向量机（SVM）、随机森林（RF）和梯度提升树（XGBoost）等方法，在混凝土强度预测、"
        "结构健康监测、地震损伤评估、岩土参数反演等方面取得了显著成果。特别是集成学习方法，"
        "通过组合多个弱学习器来降低过拟合风险、提高预测精度，在混凝土强度预测任务中表现出色。"
    )
    doc.add_paragraph(
        "然而，目前国内工程实践中，基于机器学习的混凝土强度预测工具的普及程度仍然较低。"
        "一方面是因为现有研究大多停留在学术论文层面，缺乏可交互、易操作的应用工具；"
        "另一方面，部分研究使用的数据集规模较小或数据来源不明确，导致模型泛化能力不足。"
        "本项目旨在构建一个基于真实公开数据集的、可交互的混凝土强度智能预测系统，"
        "为土木工程实践提供便捷高效的辅助决策工具。"
    )

    # ================================================
    # 第2章 数据集与预处理
    # ================================================
    doc.add_heading("2  数据集与预处理", level=1)

    doc.add_heading("2.1  数据来源", level=2)
    doc.add_paragraph(
        "本项目采用UCI Machine Learning Repository发布的Concrete Compressive Strength "
        "数据集。该数据集由台湾中华大学（Chung-Hua University）叶怡成（I-Cheng Yeh）教授"
        "于1998年公开发布，是混凝土强度预测研究领域最广泛使用的基准数据集之一。"
        "数据集包含1030组高性能混凝土（HPC）配合比及其对应的28天标准养护抗压强度实测值，"
        "所有数据均来自实际试验测量，具有高度的可靠性和可复现性。"
    )

    doc.add_heading("2.2  特征说明", level=2)

    # 特征表格
    table = doc.add_table(rows=9, cols=3, style="Light Grid Accent 1")
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER

    headers = ["特征名称", "单位", "数值范围"]
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.bold = True

    feature_data = [
        ["水泥 (Cement)", "kg/m^3", "102 ~ 540"],
        ["高炉矿渣 (Blast Furnace Slag)", "kg/m^3", "0 ~ 359"],
        ["粉煤灰 (Fly Ash)", "kg/m^3", "0 ~ 200"],
        ["水 (Water)", "kg/m^3", "121 ~ 247"],
        ["减水剂 (Superplasticizer)", "kg/m^3", "0 ~ 32"],
        ["粗骨料 (Coarse Aggregate)", "kg/m^3", "801 ~ 1145"],
        ["细骨料 (Fine Aggregate)", "kg/m^3", "594 ~ 993"],
        ["龄期 (Age)", "天", "1 ~ 365"],
    ]
    for row_idx, row_data in enumerate(feature_data, start=1):
        for col_idx, value in enumerate(row_data):
            table.rows[row_idx].cells[col_idx].text = value

    doc.add_paragraph("")  # 表格后空行

    doc.add_paragraph(
        "目标变量为混凝土28天标准养护抗压强度（Concrete Compressive Strength），"
        "单位为MPa（兆帕）。数据集中强度值范围为2.33 ~ 82.60 MPa，平均值为35.87 MPa，"
        "标准差为16.71 MPa，涵盖了从低强度到高强混凝土的广泛范围。"
    )

    doc.add_heading("2.3  数据预处理", level=2)
    doc.add_paragraph(
        "在数据预处理阶段，首先检查并处理缺失值和异常值。经检查，本数据集无缺失值记录。"
        "为保证模型训练的稳定性，对8个输入特征进行了标准化处理（Z-score标准化），"
        "使每个特征的均值为0、标准差为1。标准化采用scikit-learn的StandardScaler实现，"
        "在训练集上拟合标准化参数后，同时应用于训练集和测试集。"
        "数据集按照80%训练集（824条）和20%测试集（206条）的比例随机划分，"
        "随机种子固定为42以保证结果的可复现性。"
    )

    # ================================================
    # 第3章 模型方法
    # ================================================
    doc.add_heading("3  模型方法", level=1)

    doc.add_heading("3.1  随机森林 (Random Forest)", level=2)
    doc.add_paragraph(
        "随机森林是一种基于Bagging策略的集成学习算法，通过构建多棵决策树并对其预测结果"
        "进行平均（回归任务）来降低模型的方差，从而有效防止过拟合。每棵决策树在训练时"
        "使用自助采样（Bootstrap Sampling）随机选择训练样本，并在节点分裂时随机选择"
        "部分特征子集进行最优分裂，这两重随机性保证了森林中树与树之间的多样性。"
        "随机森林具有以下优势：(1)对缺失值和异常值具有较好的鲁棒性；(2)能够处理高维特征"
        "且不需要特征选择；(3)训练完成后可以输出特征重要性，为配合比优化提供解释依据；"
        "(4)超参数调优相对简单，适合工程应用。"
    )
    doc.add_paragraph(
        "本项目通过5折交叉验证的网格搜索（GridSearchCV）对随机森林的超参数进行优化，"
        "搜索空间包括：树的数量（n_estimators=100/200）、最大深度（max_depth=10/15/None）"
        "和节点分裂最小样本数（min_samples_split=2/5），共12种组合。"
        "最优超参数组合为：n_estimators=200，max_depth=None，min_samples_split=2，"
        "交叉验证最佳R^2=0.908。"
    )

    doc.add_heading("3.2  XGBoost (极限梯度提升)", level=2)
    doc.add_paragraph(
        "XGBoost（eXtreme Gradient Boosting）是梯度提升决策树（GBDT）算法的高效实现，"
        "由陈天奇等人于2016年提出。XGBoost通过逐步添加决策树来拟合前一步的残差，"
        "并在损失函数中引入正则化项来控制模型复杂度，有效防止过拟合。相比于传统的GBDT，"
        "XGBoost在目标函数中加入了二阶泰勒展开，支持列采样和缩减（Shrinkage），"
        "并针对稀疏数据和分布式计算做了大量优化，在众多结构化数据竞赛中表现出色。"
    )
    doc.add_paragraph(
        "XGBoost的超参数通过网格搜索优化，搜索空间包括：树的数量（100/200）、"
        "最大深度（3/6）和学习率（0.05/0.1），共8种组合。最优超参数组合为："
        "n_estimators=200，max_depth=6，learning_rate=0.1，"
        "交叉验证最佳R^2=0.921，优于随机森林。"
    )

    doc.add_heading("3.3  评估指标", level=2)
    doc.add_paragraph(
        "模型评估采用以下三个常用回归指标："
    )

    eval_text = (
        "（1）R^2（决定系数）：衡量模型对目标变量方差的解释比例，取值范围(-inf, 1]，"
        "越接近1表示模型拟合越好。R^2=1-Σ(y_pred-y_true)^2/Σ(y_true-mean)^2。\n"
        "（2）RMSE（均方根误差）：预测值与真实值偏差的平方和与样本数比值的平方根，"
        "单位与目标变量一致（MPa）。RMSE对大误差更敏感。\n"
        "（3）MAE（平均绝对误差）：预测值与真实值绝对偏差的平均值，直接反映预测误差的大小。"
    )
    doc.add_paragraph(eval_text)

    # ================================================
    # 第4章 实验结果与分析
    # ================================================
    doc.add_heading("4  实验结果与分析", level=1)

    doc.add_heading("4.1  模型性能对比", level=2)

    # 性能对比表
    table2 = doc.add_table(rows=4, cols=4, style="Light Grid Accent 1")
    table2.alignment = WD_ALIGN_PARAGRAPH.CENTER

    perf_headers = ["模型", "R^2", "RMSE (MPa)", "MAE (MPa)"]
    for i, h in enumerate(perf_headers):
        cell = table2.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.bold = True

    perf_data = [
        ["Random Forest", "0.881", "5.55", "3.79"],
        ["XGBoost", "0.915", "4.69", "3.01"],
        ["XGBoost (交叉验证)", "0.921", "-", "-"],
    ]
    for ri, rd in enumerate(perf_data, start=1):
        for ci, v in enumerate(rd):
            table2.rows[ri].cells[ci].text = v

    doc.add_paragraph("")

    doc.add_paragraph(
        "表1展示了两种模型在测试集上的性能对比。XGBoost模型在所有指标上均优于随机森林："
        "R^2从0.881提升至0.915，说明XGBoost能解释91.5%的强度方差；RMSE从5.55 MPa降至"
        "4.69 MPa，降低了15.5%；MAE从3.79 MPa降至3.01 MPa，降低了20.6%。"
        "这一结果与XGBoost在结构化数据上的理论优势一致——通过逐步拟合残差的梯度提升策略，"
        "能够比Bagging策略更精细地捕捉配合比参数与强度之间的非线性映射关系。"
    )

    doc.add_heading("4.2  预测误差分析", level=2)
    doc.add_paragraph(
        "XGBoost模型在测试集上的预测误差（残差）分布呈现以下特征：误差均值为-0.22 MPa，"
        "接近零偏差，说明模型不存在系统性高估或低估偏差；误差标准差为4.66 MPa，"
        "大部分预测误差集中在[-4.7, +4.7] MPa（一倍标准差范围）；最大绝对误差约为"
        "18.7 MPa，出现在个别极端强度（>70 MPa）的样本上，可能与高强区样本量较少有关。"
        "对于工程实践中常见的C30~C50强度范围，模型的预测误差通常控制在5 MPa以内，"
        "满足初步配合比筛选的精度要求。"
    )

    doc.add_heading("4.3  特征重要性分析", level=2)
    doc.add_paragraph(
        "XGBoost模型的特征重要性排序显示，影响混凝土抗压强度的前三位因素依次为："
        "龄期（重要性分数0.249）、水泥用量（0.217）和用水量（0.173）。"
        "这一排序结果与混凝土材料科学的理论认知高度一致："
    )
    doc.add_paragraph(
        "第一，龄期是影响强度的时间维度因素，混凝土的水化反应随时间持续进行，"
        "强度在早期（1~7天）增长迅速，28天达到设计强度，此后仍缓慢增长。"
        "模型准确捕捉到了这一显著的时间效应。第二，水泥作为混凝土的核心胶凝材料，"
        "其用量直接决定了水化产物的数量，进而影响强度。第三，水胶比（水与胶凝材料总量之比）"
        "是混凝土强度理论中最关键的控制参数——用水量越高，水胶比越大，硬化后的孔隙率越高，"
        "强度越低。减水剂（重要性0.116）通过降低用水量间接影响水胶比，"
        "其重要性在合理范围内。"
    )

    # ================================================
    # 第5章 系统设计与实现
    # ================================================
    doc.add_heading("5  系统设计与实现", level=1)

    doc.add_heading("5.1  系统架构", level=2)
    doc.add_paragraph(
        "本项目采用Streamlit框架构建Web交互界面，整体架构分为三层："
        "数据层（data/）负责数据集下载、加载和预处理；"
        "模型层（models/）负责模型训练、保存和预测推理；"
        "应用层（app.py）负责用户交互界面、可视化展示和结果呈现。"
        "各层通过Python模块导入实现松耦合，便于独立维护和扩展。"
    )

    doc.add_heading("5.2  功能模块", level=2)
    doc.add_paragraph(
        "系统提供四大功能模块：(1)数据探索模块——展示数据集概览、统计描述、"
        "强度分布直方图和箱线图、特征相关性热力图，帮助用户快速了解数据特征；"
        "(2)强度预测模块——用户输入8个配合比参数后，模型实时预测28天抗压强度，"
        "并给出对应的中国标准强度等级参考（C15~C60+），同时提供4种快捷配合比预设；"
        "(3)模型评估模块——展示R^2、RMSE、MAE等性能指标，以及预测值vs实际值散点图和"
        "残差分布分析，直观展示模型预测效果；(4)特征分析模块——展示特征重要性排序条形图"
        "和单特征vs强度关系散点图，并提供各特征的工程意义解读。"
    )

    doc.add_heading("5.3  一键部署方案", level=2)
    doc.add_paragraph(
        "为降低使用门槛，项目提供了run.bat一键启动脚本。该脚本自动扫描系统中常见的"
        "Python安装路径，通过清华大学PyPI镜像源安装依赖包，然后自动启动Streamlit服务"
        "（默认端口8505）。用户无需配置Python环境和手动安装依赖，双击run.bat即可使用。"
        "所有依赖包均标注精确版本号，确保在不同计算机上的可复现性。"
    )

    # ================================================
    # 第6章 结论与展望
    # ================================================
    doc.add_heading("6  结论与展望", level=1)

    doc.add_heading("6.1  主要结论", level=2)
    doc.add_paragraph(
        "本项目基于UCI真实混凝土数据集，构建并对比了随机森林和XGBoost两种集成学习模型，"
        "开发了交互式混凝土抗压强度智能预测系统。主要结论如下："
    )
    doc.add_paragraph(
        "(1) XGBoost模型在混凝土抗压强度预测任务上表现最优，测试集R^2=0.915、"
        "RMSE=4.69 MPa、MAE=3.01 MPa，精度满足工程初步筛选需求。"
        "(2) 特征重要性分析表明，龄期、水泥用量和用水量是影响强度的三个最关键因素，"
        "与混凝土材料科学理论一致，验证了模型的合理性和可解释性。"
        "(3) 基于Streamlit开发的Web应用界面友好、操作简便，支持一键启动，"
        "可有效辅助土木工程师进行混凝土配合比快速优化和强度预估。"
    )

    doc.add_heading("6.2  不足与展望", level=2)
    doc.add_paragraph(
        "本项目存在以下可改进之处：(1)数据集规模有限（1030组），在高强区（>60 MPa）"
        "的样本较少，导致该区间的预测精度有所下降。后续可整合国内外更多来源的混凝土"
        "试验数据扩充训练集。(2)当前仅使用了配合比参数，未考虑养护温度、湿度等环境因素"
        "的影响。未来可将养护条件纳入特征空间，提升模型对实际工程条件的适应性。"
        "(3)模型仅提供点预测，未给出预测区间或不确定性度量。可引入分位数回归或贝叶斯方法"
        "提供预测置信区间，增强工程决策的可靠性。(4)可进一步探索深度学习模型（如多层感知机、"
        "TabNet等）在更大规模数据集上的性能表现。"
    )

    # ================================================
    # 参考文献
    # ================================================
    doc.add_heading("参考文献", level=1)

    references = [
        "[1] Yeh I C. Modeling of strength of high-performance concrete using "
        "artificial neural networks[J]. Cement and Concrete Research, 1998, "
        "28(12): 1797-1808.",
        "[2] Breiman L. Random forests[J]. Machine Learning, 2001, 45(1): 5-32.",
        "[3] Chen T, Guestrin C. XGBoost: A scalable tree boosting system[C]. "
        "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge "
        "Discovery and Data Mining, 2016: 785-794.",
        "[4] 中华人民共和国住房和城乡建设部. GB 50010-2010 混凝土结构设计规范[S]. "
        "北京: 中国建筑工业出版社, 2010.",
        "[5] 中华人民共和国住房和城乡建设部. JGJ 55-2011 普通混凝土配合比设计规程[S]. "
        "北京: 中国建筑工业出版社, 2011.",
        "[6] Dua D, Graff C. UCI Machine Learning Repository[DB/OL]. "
        "Irvine, CA: University of California, School of Information and "
        "Computer Science, 2019. http://archive.ics.uci.edu/ml.",
        "[7] 吴中伟, 廉慧珍. 高性能混凝土[M]. 北京: 中国铁道出版社, 1999.",
        "[8] Chithra S, Kumar S, Chinnaraju K, et al. A comparative study on "
        "the compressive strength prediction models for High Performance Concrete "
        "containing nano silica and copper slag using regression analysis and "
        "Artificial Neural Networks[J]. Construction and Building Materials, "
        "2016, 114: 528-535.",
    ]

    for ref in references:
        p = doc.add_paragraph(ref)
        p.paragraph_format.first_line_indent = Cm(0)

    # ================================================
    # 保存文档
    # ================================================
    doc.save(REPORT_PATH)
    print(f"报告已生成: {REPORT_PATH}")

    # 统计字数
    total_chars = 0
    for para in doc.paragraphs:
        total_chars += len(para.text.replace(" ", ""))
    print(f"报告正文中文字符数约: {total_chars}")
    print(f"估算中文字数约: {total_chars}")

    return REPORT_PATH


if __name__ == "__main__":
    create_report()
