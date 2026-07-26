"""
混凝土抗压强度预测模型训练脚本
------------------------------------
训练两个模型进行对比:
  1. Random Forest (随机森林) - 鲁棒性好, 可解释性强
  2. XGBoost - 梯度提升树, 精度通常最高

评估指标:
  - R^2 (决定系数): 模型解释的方差比例, 越接近1越好
  - RMSE (均方根误差): 预测值与真实值的平均偏差(MPa)
  - MAE (平均绝对误差): 预测误差的绝对平均值(MPa)

模型保存为 .pkl 文件供 app.py 加载使用
"""

import os
import sys
import tempfile
import numpy as np
import pandas as pd

# 优先使用 joblib (跨版本兼容), 降级到 pickle
try:
    import joblib as _serializer
except ImportError:
    import pickle as _serializer

# 解决Windows中文用户名路径导致joblib编码错误的问题
# 将joblib临时目录重定向到不含中文的路径
import platform as _platform
if _platform.system() == "Windows":
    _temp_dir = os.path.join(tempfile.gettempdir(), "joblib_concrete")
    os.makedirs(_temp_dir, exist_ok=True)
    os.environ["JOBLIB_TEMP_FOLDER"] = _temp_dir

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from data.load_concrete_data import get_data, COLUMN_NAMES, TARGET_COLUMN

# 模型保存目录
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
RF_MODEL_PATH = os.path.join(MODEL_DIR, "random_forest.pkl")
XGB_MODEL_PATH = os.path.join(MODEL_DIR, "xgboost.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
BEST_MODEL_PATH = os.path.join(MODEL_DIR, "best_model.pkl")


def prepare_data(test_size=0.2, random_state=42):
    """准备训练/测试数据

    参数:
        test_size: 测试集比例, 默认20%
        random_state: 随机种子, 保证结果可复现

    返回:
        X_train, X_test, y_train, y_test, scaler
    """
    print("=" * 50)
    print("准备数据...")
    print("=" * 50)

    # 加载数据
    df = get_data()
    print(f"总样本数: {len(df)}")

    # 分离特征和目标
    X = df[COLUMN_NAMES].values
    y = df[TARGET_COLUMN].values

    # 检查数据质量
    print(f"特征缺失值: {np.isnan(X).sum()}")
    print(f"目标缺失值: {np.isnan(y).sum()}")
    print(f"目标范围: {y.min():.2f} ~ {y.max():.2f} MPa")

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    print(f"训练集: {len(X_train)} 样本")
    print(f"测试集: {len(X_test)} 样本")

    # 标准化(对树模型不是必需, 但保留以便后续使用)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    return X_train_scaled, X_test_scaled, y_train, y_test, scaler


def train_random_forest(X_train, y_train):
    """训练随机森林模型(含超参数调优)

    随机森林通过集成多棵决策树来降低过拟合风险,
    在混凝土强度预测中表现优异, 因为能捕捉特征间的非线性关系
    """
    print("\n" + "=" * 50)
    print("训练 Random Forest 模型...")
    print("=" * 50)

    # 定义超参数搜索空间(精简版, 避免训练时间过长)
    param_grid = {
        "n_estimators": [100, 200],             # 树的数量
        "max_depth": [10, 15, None],            # 最大深度
        "min_samples_split": [2, 5],            # 节点分裂最小样本数
    }

    # 网格搜索(5折交叉验证, 单线程避免中文路径bug)
    rf_base = RandomForestRegressor(random_state=42)
    grid_search = GridSearchCV(
        rf_base, param_grid, cv=5,
        scoring="r2", n_jobs=1, verbose=1
    )
    grid_search.fit(X_train, y_train)

    best_rf = grid_search.best_estimator_
    print(f"最佳超参数: {grid_search.best_params_}")
    print(f"交叉验证最佳R^2: {grid_search.best_score_:.4f}")

    return best_rf


def train_xgboost(X_train, y_train):
    """训练XGBoost模型

    XGBoost是梯度提升算法的优化实现,
    在很多结构化数据竞赛中占据主导地位
    """
    print("\n" + "=" * 50)
    print("训练 XGBoost 模型...")
    print("=" * 50)

    try:
        from xgboost import XGBRegressor

        param_grid = {
            "n_estimators": [100, 200],
            "max_depth": [3, 6],
            "learning_rate": [0.05, 0.1],
        }

        xgb_base = XGBRegressor(random_state=42, verbosity=0)
        grid_search = GridSearchCV(
            xgb_base, param_grid, cv=5,
            scoring="r2", n_jobs=1, verbose=1
        )
        grid_search.fit(X_train, y_train)

        best_xgb = grid_search.best_estimator_
        print(f"最佳超参数: {grid_search.best_params_}")
        print(f"交叉验证最佳R^2: {grid_search.best_score_:.4f}")

        return best_xgb

    except ImportError:
        print("XGBoost未安装, 跳过XGBoost训练")
        return None


def evaluate_model(model, X_test, y_test, model_name):
    """评估模型性能

    参数:
        model: 训练好的模型
        X_test: 测试集特征
        y_test: 测试集真实值
        model_name: 模型名称(用于打印)

    返回:
        dict: 包含R^2, RMSE, MAE的字典
    """
    y_pred = model.predict(X_test)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)

    print(f"\n--- {model_name} 评估结果 ---")
    print(f"R^2  (决定系数):    {r2:.4f}  (越接近1越好)")
    print(f"RMSE (均方根误差):  {rmse:.2f} MPa")
    print(f"MAE  (平均绝对误差): {mae:.2f} MPa")

    # 打印预测误差分布
    errors = y_test - y_pred
    print(f"误差范围: {errors.min():.2f} ~ {errors.max():.2f} MPa")
    print(f"误差标准差: {errors.std():.2f} MPa")

    return {"r2": r2, "rmse": rmse, "mae": mae, "model": model}


def save_model(model, filepath, model_name):
    """保存模型到磁盘"""
    _serializer.dump(model, filepath)
    print(f"{model_name} 已保存至: {filepath}")


def train_all():
    """训练所有模型并保存最佳模型"""
    # 准备数据
    X_train, X_test, y_train, y_test, scaler = prepare_data()

    # 保存标准化器
    save_model(scaler, SCALER_PATH, "StandardScaler")

    # 训练模型
    rf_model = train_random_forest(X_train, y_train)
    rf_result = evaluate_model(rf_model, X_test, y_test, "Random Forest")
    save_model(rf_model, RF_MODEL_PATH, "Random Forest")

    xgb_model = train_xgboost(X_train, y_train)
    if xgb_model is not None:
        xgb_result = evaluate_model(xgb_model, X_test, y_test, "XGBoost")
        save_model(xgb_model, XGB_MODEL_PATH, "XGBoost")

        # 选择最佳模型
        if rf_result["r2"] >= xgb_result["r2"]:
            best_model = rf_model
            best_name = "Random Forest"
        else:
            best_model = xgb_model
            best_name = "XGBoost"
    else:
        best_model = rf_model
        best_name = "Random Forest"

    save_model(best_model, BEST_MODEL_PATH, f"最佳模型({best_name})")

    # 写入 scikit-learn 版本标记, 用于检测版本变化自动重训
    import sklearn
    _version_file = os.path.join(MODEL_DIR, "_sklearn_version.txt")
    with open(_version_file, "w") as vf:
        vf.write(sklearn.__version__)

    print("\n" + "=" * 50)
    print(f"训练完成! 最佳模型: {best_name}")
    print(f"模型文件位置: {BEST_MODEL_PATH}")
    print("=" * 50)

    return best_model


if __name__ == "__main__":
    train_all()
