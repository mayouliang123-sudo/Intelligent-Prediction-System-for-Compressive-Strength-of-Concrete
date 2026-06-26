# 混凝土抗压强度智能预测系统

基于机器学习的混凝土28天抗压强度预测工具。使用UCI真实数据集训练Random Forest和XGBoost模型, 支持配合比参数输入和强度预测。

## 项目结构

```
土木2/
├── app.py                  # Streamlit主程序 (数据探索/预测/评估/特征分析)
├── run.bat                 # 一键启动脚本
├── requirements.txt        # Python依赖 (精确版本号)
├── README.md               # 项目说明
├── data/
│   ├── __init__.py
│   └── load_concrete_data.py   # 数据集下载与加载
├── models/
│   ├── __init__.py             # 模型加载与预测接口
│   └── train_models.py         # 模型训练脚本 (RF + XGBoost)
└── llm/
    └── __init__.py
```

## 环境要求

| 依赖 | 版本 |
|------|------|
| Python | 3.11 |
| Streamlit | 1.38.0 |
| scikit-learn | 1.4.0 |
| XGBoost | 3.2.0 |
| Pandas | 2.2.0 |
| NumPy | 1.26.3 |
| Matplotlib | 3.8.2 |

## 快速启动

### 方式一: 双击运行 (推荐)

直接双击 `run.bat`, 自动安装依赖并启动应用。

### 方式二: 命令行

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
streamlit run app.py --server.port 8505
```

启动后浏览器访问: **http://localhost:8505**

## 功能模块

| 模块 | 功能说明 |
|------|---------|
| 数据探索 | 数据集概览、统计描述、强度分布直方图、特征相关性热力图 |
| 强度预测 | 输入8个配合比参数, 预测28天抗压强度, 含4种快捷预设 |
| 模型评估 | R^2/RMSE/MAE指标、预测vs实际散点图、残差分布分析 |
| 特征分析 | 特征重要性排序、单特征vs强度关系图、工程意义解读 |

## 数据集说明

- **来源**: UCI Machine Learning Repository - Concrete Compressive Strength
- **作者**: I-Cheng Yeh (中华大学)
- **样本**: 1030组高性能混凝土配合比
- **特征**: 8个 (水泥、矿渣、粉煤灰、水、减水剂、粗骨料、细骨料、龄期)
- **目标**: 28天抗压强度 (MPa)

## 技术栈

- **前端**: Streamlit (Python Web框架)
- **模型**: Random Forest + XGBoost (集成学习)
- **数据处理**: Pandas + NumPy
- **可视化**: Matplotlib
- **模型持久化**: Pickle (joblib)

## 适用场景

- 混凝土配合比优化设计
- 新建工程强度预评估
- 材料用量-强度关系教学演示
- 土木工程材料课程实验辅助
