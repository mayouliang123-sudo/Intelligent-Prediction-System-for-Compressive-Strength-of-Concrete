# -*- coding: utf-8 -*-
"""
混凝土抗压强度智能预测系统
================================
基于机器学习的混凝土28天抗压强度预测工具

数据集: UCI Concrete Compressive Strength (1030条真实数据)
模型:   Random Forest + XGBoost
框架:   Streamlit

适用场景:
  - 混凝土配合比优化设计
  - 新建工程强度预估
  - 材料用量与强度关系分析
"""

import sys
import os
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import platform

# ============================================================
# 跨平台中文字体设置
# ============================================================
if platform.system() == "Windows":
    # Windows: 使用系统自带中文字体
    matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "WenQuanYi Zen Hei"]
else:
    # Linux (Streamlit Cloud): 使用 packages.txt 安装的 WenQuanYi Zen Hei
    matplotlib.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei", "SimHei", "Microsoft YaHei"]
matplotlib.rcParams["axes.unicode_minus"] = False

import streamlit as st

# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.load_concrete_data import (
    get_data, COLUMN_NAMES, TARGET_COLUMN, FEATURE_NAMES_ZH
)
from models import predict_strength, get_feature_importance, load_model

# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="混凝土强度预测系统",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 侧边栏 - 导航
# ============================================================
st.sidebar.title("混凝土强度预测系统")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "功能导航",
    ["数据探索", "强度预测", "模型评估", "特征分析"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.caption("基于 UCI 混凝土抗压强度数据集")
st.sidebar.caption(f"样本: 1030 | 特征: 8 | 模型: RF + XGBoost")

# ============================================================
# 加载数据
# ============================================================
@st.cache_data
def load_data():
    """缓存数据加载, 避免重复读取"""
    return get_data()

@st.cache_resource
def load_prediction_model():
    """缓存模型加载"""
    return load_model()

df = load_data()
model, scaler = load_prediction_model()

# ============================================================
# 页面1: 数据探索
# ============================================================
if page == "数据探索":
    st.title("混凝土抗压强度数据探索")
    st.markdown("""
    本系统使用 **UCI Machine Learning Repository** 的混凝土抗压强度真实数据集。
    该数据集由 I-Cheng Yeh 教授于1998年发布, 包含1030组高性能混凝土配合比及其28天抗压强度实测值,
    是土木工程领域机器学习研究的经典基准数据集。
    """)

    # 数据概览
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("样本数量", f"{len(df)}")
    with col2:
        st.metric("特征数量", f"{len(COLUMN_NAMES)}")
    with col3:
        st.metric("强度范围", f"{df[TARGET_COLUMN].min():.1f} ~ {df[TARGET_COLUMN].max():.1f} MPa")
    with col4:
        st.metric("平均强度", f"{df[TARGET_COLUMN].mean():.1f} MPa")

    st.markdown("---")

    # 数据表格
    st.subheader("原始数据预览")
    st.dataframe(
        df.style.format("{:.2f}"),
        use_container_width=True,
        height=300
    )

    # 统计描述
    st.subheader("数据统计描述")
    desc_df = df.describe().T
    desc_df.columns = ["样本数", "均值", "标准差", "最小值", "25%分位", "中位数", "75%分位", "最大值"]
    st.dataframe(desc_df.style.format("{:.2f}"), use_container_width=True)

    # 强度分布
    st.subheader("抗压强度分布")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    # 直方图
    axes[0].hist(df[TARGET_COLUMN], bins=30, edgecolor="black", alpha=0.7, color="steelblue")
    axes[0].axvline(df[TARGET_COLUMN].mean(), color="red", linestyle="--", label=f"均值={df[TARGET_COLUMN].mean():.1f}")
    axes[0].set_xlabel("抗压强度 (MPa)")
    axes[0].set_ylabel("频数")
    axes[0].set_title("抗压强度分布直方图")
    axes[0].legend()

    # 箱线图
    axes[1].boxplot(df[TARGET_COLUMN], vert=True, patch_artist=True,
                    boxprops=dict(facecolor="steelblue", alpha=0.7))
    axes[1].set_ylabel("抗压强度 (MPa)")
    axes[1].set_title("抗压强度箱线图")
    axes[1].set_xticklabels(["抗压强度"])

    st.pyplot(fig)
    plt.close()

    # 特征相关性热力图
    st.subheader("特征相关性分析")
    corr = df.corr()

    fig2, ax2 = plt.subplots(figsize=(10, 8))
    im = ax2.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax2.set_xticks(range(len(corr.columns)))
    ax2.set_yticks(range(len(corr.columns)))
    ax2.set_xticklabels(corr.columns, rotation=45, ha="right", fontsize=9)
    ax2.set_yticklabels(corr.columns, fontsize=9)
    ax2.set_title("特征相关性热力图", fontsize=14)

    # 添加数值标注
    for i in range(len(corr.columns)):
        for j in range(len(corr.columns)):
            ax2.text(j, i, f"{corr.values[i, j]:.2f}",
                     ha="center", va="center", fontsize=7,
                     color="white" if abs(corr.values[i, j]) > 0.5 else "black")

    plt.colorbar(im, ax=ax2, shrink=0.8)
    st.pyplot(fig2)
    plt.close()

# ============================================================
# 页面2: 强度预测
# ============================================================
elif page == "强度预测":
    st.title("混凝土抗压强度预测")
    st.markdown("输入混凝土配合比参数, 模型将预测28天抗压强度。参数范围基于数据集统计, 超出范围可能导致预测偏差。")

    st.markdown("---")

    # ================================================
    # 初始化 session_state 中的配合比参数 (首次访问时)
    # ================================================
    defaults = {
        "cement": 350.0, "blast_furnace_slag": 80.0, "fly_ash": 50.0,
        "water": 180.0, "superplasticizer": 6.0,
        "coarse_aggregate": 960.0, "fine_aggregate": 750.0, "age": 28,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # ================================================
    # 快捷预设按钮 (放在输入区上方, 避免 st.rerun() 问题)
    # ================================================
    st.subheader("快捷预设")
    preset_cols = st.columns(4)

    presets = {
        "高强C50": dict(cement=480, blast_furnace_slag=0, fly_ash=0,
                        water=153, superplasticizer=8.5,
                        coarse_aggregate=1050, fine_aggregate=700, age=28),
        "普通C30": dict(cement=320, blast_furnace_slag=60, fly_ash=40,
                        water=175, superplasticizer=4.0,
                        coarse_aggregate=970, fine_aggregate=780, age=28),
        "大掺量矿渣": dict(cement=200, blast_furnace_slag=250, fly_ash=0,
                           water=170, superplasticizer=5.0,
                           coarse_aggregate=950, fine_aggregate=720, age=28),
        "高粉煤灰": dict(cement=220, blast_furnace_slag=0, fly_ash=150,
                         water=165, superplasticizer=3.0,
                         coarse_aggregate=980, fine_aggregate=740, age=28),
    }

    for idx, (name, values) in enumerate(presets.items()):
        with preset_cols[idx]:
            if st.button(name, use_container_width=True, key=f"preset_{idx}"):
                for k, v in values.items():
                    st.session_state[k] = v

    # ================================================
    # 配合比参数输入 (绑定 session_state)
    # ================================================
    st.markdown("---")
    st.subheader("配合比参数输入")

    col1, col2, col3 = st.columns(3)

    with col1:
        cement = st.number_input(
            "水泥 (kg/m^3)", key="cement",
            min_value=100.0, max_value=600.0, step=10.0,
            help="每立方米混凝土的水泥用量"
        )
        water = st.number_input(
            "水 (kg/m^3)", key="water",
            min_value=100.0, max_value=300.0, step=1.0,
            help="每立方米混凝土的用水量"
        )
        superplasticizer = st.number_input(
            "减水剂 (kg/m^3)", key="superplasticizer",
            min_value=0.0, max_value=40.0, step=0.5,
            help="每立方米混凝土的减水剂用量"
        )

    with col2:
        blast_furnace_slag = st.number_input(
            "高炉矿渣 (kg/m^3)", key="blast_furnace_slag",
            min_value=0.0, max_value=400.0, step=10.0,
            help="每立方米混凝土的高炉矿渣用量(GGBS)"
        )
        coarse_aggregate = st.number_input(
            "粗骨料 (kg/m^3)", key="coarse_aggregate",
            min_value=700.0, max_value=1200.0, step=10.0,
            help="每立方米混凝土的粗骨料(石子)用量"
        )
        fine_aggregate = st.number_input(
            "细骨料 (kg/m^3)", key="fine_aggregate",
            min_value=500.0, max_value=1000.0, step=10.0,
            help="每立方米混凝土的细骨料(砂)用量"
        )

    with col3:
        fly_ash = st.number_input(
            "粉煤灰 (kg/m^3)", key="fly_ash",
            min_value=0.0, max_value=250.0, step=10.0,
            help="每立方米混凝土的粉煤灰用量"
        )
        age = st.number_input(
            "龄期 (天)", key="age",
            min_value=1, max_value=365, step=1,
            help="混凝土养护龄期(天), 标准为28天"
        )

    # ================================================
    # 执行预测
    # ================================================
    st.markdown("---")
    predict_btn = st.button("开始预测强度", type="primary", use_container_width=True)

    if predict_btn:
        with st.spinner("正在计算..."):
            result = predict_strength(
                cement=float(cement),
                blast_furnace_slag=float(blast_furnace_slag),
                fly_ash=float(fly_ash),
                water=float(water),
                superplasticizer=float(superplasticizer),
                coarse_aggregate=float(coarse_aggregate),
                fine_aggregate=float(fine_aggregate),
                age=int(age)
            )

        if result["status"] == "success":
            strength_val = result["prediction"]

            # 强度等级仪表盘效果
            if strength_val < 20:
                gauge_color = "red"
                grade_label = "C15以下"
            elif strength_val < 40:
                gauge_color = "orange"
                grade_label = "C20~C35"
            elif strength_val < 60:
                gauge_color = "blue"
                grade_label = "C40~C55"
            else:
                gauge_color = "green"
                grade_label = "C60+"

            # 大号结果显示
            st.markdown(
                f"<div style='text-align:center; padding:20px; "
                f"border:3px solid {gauge_color}; border-radius:10px; "
                f"margin:10px 0;'>"
                f"<p style='font-size:18px; color:gray; margin:0;'>预测28天抗压强度</p>"
                f"<p style='font-size:48px; font-weight:bold; color:{gauge_color}; "
                f"margin:10px 0;'>{strength_val:.1f} <span style='font-size:20px;'>MPa</span></p>"
                f"<p style='font-size:16px; margin:5px;'>强度等级: {grade_label}</p>"
                f"</div>",
                unsafe_allow_html=True
            )

            st.progress(min(strength_val / 80.0, 1.0),
                        text=f"强度等级: {grade_label}")
            st.caption(result["message"])

        elif result["status"] == "warning":
            st.warning(f"预测抗压强度: **{result['prediction']} MPa**")
            st.caption(result["message"])
        else:
            st.error(result["message"])

    # 底部使用说明
    st.markdown("---")
    st.info(
        "**使用说明**: "
        "本预测基于UCI混凝土数据集训练的机器学习模型。"
        "输入参数时请确保数值在合理范围内。"
        "对于特殊混凝土(如超高强、纤维混凝土等), 预测结果仅供参考。"
        "实际工程中请以试块28天标准养护抗压试验结果为准。"
    )

# ============================================================
# 页面3: 模型评估
# ============================================================
elif page == "模型评估":
    st.title("模型性能评估")
    st.markdown("展示训练过程中模型的性能指标和预测效果分析。")

    # 模型信息
    st.subheader("模型信息")
    model_type = type(model).__name__
    col1, col2 = st.columns(2)
    with col1:
        st.metric("模型类型", model_type)
    with col2:
        n_est = getattr(model, "n_estimators", "N/A")
        st.metric("树的数量", n_est)

    st.markdown("---")

    # 使用测试集评估
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

    X = df[COLUMN_NAMES].values
    y = df[TARGET_COLUMN].values

    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    X_test_scaled = scaler.transform(X_test)
    y_pred = model.predict(X_test_scaled)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)

    # 性能指标卡片
    st.subheader("测试集性能指标 (206条样本)")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("R^2 (决定系数)", f"{r2:.4f}", help="越接近1表示模型解释力越强")
    with col2:
        st.metric("RMSE (均方根误差)", f"{rmse:.2f} MPa")
    with col3:
        st.metric("MAE (平均绝对误差)", f"{mae:.2f} MPa")
    with col4:
        error_pct = (rmse / y_test.mean()) * 100
        st.metric("相对误差", f"{error_pct:.1f}%")

    # 预测vs实际散点图
    st.subheader("预测值 vs 实际值")
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # 散点图
    axes[0].scatter(y_test, y_pred, alpha=0.6, edgecolors="black", linewidth=0.5)
    axes[0].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()],
                 "r--", linewidth=2, label="完美预测线")
    axes[0].set_xlabel("实际强度 (MPa)")
    axes[0].set_ylabel("预测强度 (MPa)")
    axes[0].set_title(f"预测 vs 实际 (R^2={r2:.3f}, RMSE={rmse:.2f} MPa)")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # 残差图
    residuals = y_test - y_pred
    axes[1].scatter(y_pred, residuals, alpha=0.6, edgecolors="black", linewidth=0.5)
    axes[1].axhline(y=0, color="r", linestyle="--", linewidth=2)
    axes[1].axhline(y=rmse, color="orange", linestyle=":", label=f"+RMSE ({rmse:.1f})")
    axes[1].axhline(y=-rmse, color="orange", linestyle=":", label=f"-RMSE ({rmse:.1f})")
    axes[1].set_xlabel("预测强度 (MPa)")
    axes[1].set_ylabel("残差 (实际-预测, MPa)")
    axes[1].set_title("残差分布图")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    st.pyplot(fig)
    plt.close()

    # 残差分布直方图
    st.subheader("预测误差分布")
    fig3, ax3 = plt.subplots(figsize=(8, 4))
    ax3.hist(residuals, bins=30, edgecolor="black", alpha=0.7, color="steelblue")
    ax3.axvline(0, color="red", linestyle="--", linewidth=2, label="零误差线")
    ax3.set_xlabel("预测误差 (MPa)")
    ax3.set_ylabel("频数")
    ax3.set_title("预测误差分布直方图")
    ax3.legend()
    st.pyplot(fig3)
    plt.close()

# ============================================================
# 页面4: 特征分析
# ============================================================
elif page == "特征分析":
    st.title("特征重要性分析")
    st.markdown("分析影响混凝土抗压强度的关键因素, 为配合比优化提供数据支持。")

    # 特征重要性
    st.subheader("特征重要性排序")
    importance_data = get_feature_importance()

    if importance_data:
        import_df = pd.DataFrame(importance_data)
        import_df["百分比"] = import_df["importance"] * 100

        col1, col2 = st.columns([3, 2])
        with col1:
            fig, ax = plt.subplots(figsize=(8, 5))
            colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(import_df)))
            bars = ax.barh(range(len(import_df)),
                          [d["importance"] for d in importance_data],
                          color=colors, edgecolor="black")
            ax.set_yticks(range(len(import_df)))
            ax.set_yticklabels([d["feature"] for d in importance_data])
            ax.set_xlabel("重要性分数")
            ax.set_title("特征重要性排名 (Random Forest)")
            ax.invert_yaxis()
            # 标注数值
            for i, (bar, d) in enumerate(zip(bars, importance_data)):
                ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2,
                        f"{d['importance']:.3f}", va="center")
            st.pyplot(fig)
            plt.close()

        with col2:
            st.dataframe(
                import_df[["feature", "importance", "百分比"]]
                .style.format({"importance": "{:.4f}", "百分比": "{:.1f}%"})
                .background_gradient(subset=["百分比"], cmap="Blues"),
                use_container_width=True,
                height=350
            )

    st.markdown("---")

    # 单特征 vs 强度散点图
    st.subheader("特征与抗压强度的关系")
    selected_feature = st.selectbox(
        "选择特征查看与强度的关系:",
        options=list(FEATURE_NAMES_ZH.keys()),
        format_func=lambda x: FEATURE_NAMES_ZH[x]
    )

    fig4, ax4 = plt.subplots(figsize=(10, 5))
    ax4.scatter(df[selected_feature], df[TARGET_COLUMN],
                alpha=0.5, edgecolors="black", linewidth=0.3, s=30)
    ax4.set_xlabel(FEATURE_NAMES_ZH[selected_feature])
    ax4.set_ylabel("抗压强度 (MPa)")
    ax4.set_title(f"{FEATURE_NAMES_ZH[selected_feature]} vs 抗压强度")
    ax4.grid(True, alpha=0.3)
    st.pyplot(fig4)
    plt.close()

    # 工程解读
    st.markdown("---")
    st.subheader("工程意义解读")

    interpretations = {
        "cement": "水泥是决定混凝土强度的核心材料。增加水泥用量通常提高强度, "
                  "但过多可能导致水化热过高、成本增加和收缩裂缝。",
        "water": "水胶比是影响强度的关键因素。用水量过高会稀释水泥浆体, "
                 "降低强度; 过低则影响工作性。减水剂可在不增加用水量的前提下改善工作性。",
        "blast_furnace_slag": "高炉矿渣(GGBS)作为矿物掺合料, 可替代部分水泥。"
                              "适量掺入可提高后期强度、改善耐久性, 但早期强度发展较慢。",
        "fly_ash": "粉煤灰是火电厂副产品, 掺入混凝土可改善工作性、降低水化热。"
                   "但粉煤灰活性较低, 早期强度贡献较小, 后期强度持续增长。",
        "superplasticizer": "减水剂可在保持工作性的前提下显著降低用水量, "
                            "间接提高强度。是配制高强高性能混凝土的关键外加剂。",
        "coarse_aggregate": "粗骨料构成混凝土骨架。骨料强度、粒形和级配均影响混凝土整体强度。"
                            "高强度混凝土对粗骨料质量要求更高。",
        "fine_aggregate": "细骨料填充粗骨料空隙, 与水泥浆体共同形成砂浆。"
                          "砂率(细骨料占比)影响混凝土的密实度和工作性。",
        "age": "龄期是混凝土强度发展的时间维度。标准养护条件下, "
               "混凝土28天达到设计强度, 此后强度仍缓慢增长。"
    }

    if selected_feature in interpretations:
        st.info(interpretations[selected_feature])

# ============================================================
# 页脚
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown(
    "<small>混凝土抗压强度智能预测系统 v1.0<br>"
    "数据集: UCI Concrete Compressive Strength<br>"
    "模型: Random Forest + XGBoost</small>",
    unsafe_allow_html=True
)
