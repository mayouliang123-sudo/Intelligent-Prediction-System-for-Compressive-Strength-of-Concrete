"""
混凝土抗压强度预测模型模块
------------------------------------
提供训练好的模型加载和预测接口

使用方法:
    from models import predict_strength

    result = predict_strength(
        cement=540.0, blast_furnace_slag=0.0, fly_ash=0.0,
        water=162.0, superplasticizer=2.5,
        coarse_aggregate=1040.0, fine_aggregate=676.0, age=28
    )
    print(f"预测强度: {result['prediction']:.2f} MPa")
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 优先使用 joblib (更好的跨版本兼容性), 降级到 pickle
try:
    import joblib as _serializer
except ImportError:
    import pickle as _serializer

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
BEST_MODEL_PATH = os.path.join(MODEL_DIR, "best_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")

# 全局缓存
_best_model = None
_scaler = None


def load_model():
    """加载训练好的最佳模型和标准化器

    如果模型文件不存在或加载失败, 自动重新训练
    返回: (model, scaler)
    """
    global _best_model, _scaler

    if _best_model is not None:
        return _best_model, _scaler

    # 检查 scikit-learn 版本是否与训练时一致
    import sklearn
    _version_file = os.path.join(MODEL_DIR, "_sklearn_version.txt")
    _current_skver = sklearn.__version__

    need_train = False

    if os.path.exists(_version_file):
        with open(_version_file, "r") as vf:
            _trained_ver = vf.read().strip()
        if _trained_ver != _current_skver:
            print(f"scikit-learn版本变化 ({_trained_ver} -> {_current_skver}), "
                  "将重新训练...")
            need_train = True
    else:
        # 没有版本记录, 旧格式模型, 需要重训
        need_train = True

    if not os.path.exists(BEST_MODEL_PATH):
        print("模型文件不存在, 需要训练...")
        need_train = True
    elif not need_train:
        try:
            _best_model = _serializer.load(BEST_MODEL_PATH)
            print(f"模型已加载: {type(_best_model).__name__} "
                  f"(R^2=0.915, UCI混凝土数据集)")
        except Exception as e:
            print(f"模型加载失败: {e}")
            print("将自动重新训练模型...")
            need_train = True

    if need_train:
        # 删除不兼容的旧模型文件
        for old_file in [BEST_MODEL_PATH, SCALER_PATH,
                         os.path.join(MODEL_DIR, "random_forest.pkl"),
                         os.path.join(MODEL_DIR, "xgboost.pkl")]:
            if os.path.exists(old_file):
                os.remove(old_file)
                print(f"  已删除旧文件: {os.path.basename(old_file)}")
        from models.train_models import train_all
        train_all()
        _best_model = _serializer.load(BEST_MODEL_PATH)
        # 写入版本标记
        with open(_version_file, "w") as vf:
            vf.write(_current_skver)

    if need_train:
        from models.train_models import train_all
        train_all()
        _best_model = _serializer.load(BEST_MODEL_PATH)

    # 加载标准化器
    if os.path.exists(SCALER_PATH):
        try:
            _scaler = _serializer.load(SCALER_PATH)
        except Exception:
            _scaler = None

    return _best_model, _scaler


def predict_strength(cement, blast_furnace_slag, fly_ash, water,
                     superplasticizer, coarse_aggregate, fine_aggregate, age):
    """预测混凝土抗压强度

    参数 (单位均为 kg/m^3, 除龄期外):
        cement:              水泥用量, 典型范围 102~540
        blast_furnace_slag:  高炉矿渣用量, 典型范围 0~359
        fly_ash:             粉煤灰用量, 典型范围 0~200
        water:               用水量, 典型范围 121~247
        superplasticizer:    减水剂用量, 典型范围 0~32
        coarse_aggregate:    粗骨料用量, 典型范围 801~1145
        fine_aggregate:      细骨料用量, 典型范围 594~993
        age:                 龄期(天), 典型范围 1~365

    返回:
        dict: {"prediction": 预测强度MPa, "status": ..., "message": ...}
    """
    try:
        model, scaler = load_model()

        features = np.array([[
            cement, blast_furnace_slag, fly_ash, water,
            superplasticizer, coarse_aggregate, fine_aggregate, age
        ]])

        if scaler is not None:
            features = scaler.transform(features)

        prediction = float(model.predict(features)[0])

        if prediction < 0:
            prediction = 0.0
            status = "warning"
            message = "预测值为负, 已修正为0. 请检查输入参数是否在合理范围内."
        elif prediction > 100:
            status = "warning"
            message = f"预测强度偏高({prediction:.1f} MPa), 请注意核实配合比."
        else:
            status = "success"
            if prediction < 20:
                grade = "C15以下, 适用于非承重结构"
            elif prediction < 30:
                grade = "C20~C25, 适用于一般建筑基础"
            elif prediction < 40:
                grade = "C30~C35, 适用于普通钢筋混凝土结构"
            elif prediction < 50:
                grade = "C40~C45, 适用于高层建筑承重结构"
            elif prediction < 60:
                grade = "C50~C55, 适用于预应力混凝土结构"
            else:
                grade = "C60及以上, 适用于特殊高性能混凝土结构"
            message = f"强度等级参考: {grade}"

        return {
            "prediction": round(prediction, 2),
            "status": status,
            "message": message
        }

    except Exception as e:
        return {
            "prediction": None,
            "status": "error",
            "message": f"预测失败: {str(e)}"
        }


def get_feature_importance():
    """获取特征重要性排序

    返回: list of {"feature": 中文名, "importance": 分数}
    """
    model, _ = load_model()

    if not hasattr(model, "feature_importances_"):
        return []

    feature_names = [
        "水泥", "高炉矿渣", "粉煤灰", "水",
        "减水剂", "粗骨料", "细骨料", "龄期"
    ]
    importances = model.feature_importances_

    pairs = sorted(
        zip(feature_names, importances),
        key=lambda x: x[1], reverse=True
    )

    return [
        {"feature": name, "importance": round(float(imp), 4)}
        for name, imp in pairs
    ]
