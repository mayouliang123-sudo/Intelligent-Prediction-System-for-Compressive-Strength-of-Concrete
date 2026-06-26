"""
混凝土抗压强度数据集加载模块
------------------------------------
数据来源: UCI Machine Learning Repository
数据集: Concrete Compressive Strength Data Set
样本数: 1030条 | 特征数: 8个 | 目标: 混凝土抗压强度(MPa)

特征说明(单位均为 kg/m^3 除龄期外):
  - cement: 水泥用量
  - blast_furnace_slag: 高炉矿渣用量
  - fly_ash: 粉煤灰用量
  - water: 用水量
  - superplasticizer: 减水剂用量
  - coarse_aggregate: 粗骨料用量
  - fine_aggregate: 细骨料用量
  - age: 龄期(天)

参考文献:
  I-Cheng Yeh, "Modeling of strength of high-performance concrete
  using artificial neural networks," Cement and Concrete Research,
  Vol. 28, No. 12, pp. 1797-1808 (1998).
"""

import os
import ssl
import urllib.request
import pandas as pd

# 数据集下载地址(多个备用源)
DATA_URLS = [
    # 备用1: UCI官方HTTPS
    "https://archive.ics.uci.edu/ml/machine-learning-databases/concrete/compressive/Concrete_Data.xls",
    # 备用2: UCI官方HTTP
    "http://archive.ics.uci.edu/ml/machine-learning-databases/concrete/compressive/Concrete_Data.xls",
]

# 本地数据文件路径
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
XLS_PATH = os.path.join(DATA_DIR, "Concrete_Data.xls")
CSV_PATH = os.path.join(DATA_DIR, "concrete_data.csv")

# 列名(英文 -> 中文映射)
COLUMN_NAMES = [
    "cement",              # 水泥 (kg/m^3)
    "blast_furnace_slag",  # 高炉矿渣 (kg/m^3)
    "fly_ash",             # 粉煤灰 (kg/m^3)
    "water",               # 水 (kg/m^3)
    "superplasticizer",    # 减水剂 (kg/m^3)
    "coarse_aggregate",    # 粗骨料 (kg/m^3)
    "fine_aggregate",      # 细骨料 (kg/m^3)
    "age",                 # 龄期 (天)
]

TARGET_COLUMN = "concrete_compressive_strength"  # 混凝土抗压强度 (MPa)

FEATURE_NAMES_ZH = {
    "cement": "水泥(kg/m^3)",
    "blast_furnace_slag": "高炉矿渣(kg/m^3)",
    "fly_ash": "粉煤灰(kg/m^3)",
    "water": "水(kg/m^3)",
    "superplasticizer": "减水剂(kg/m^3)",
    "coarse_aggregate": "粗骨料(kg/m^3)",
    "fine_aggregate": "细骨料(kg/m^3)",
    "age": "龄期(天)",
}


def download_dataset():
    """从UCI下载混凝土数据集(XLS格式)

    尝试多个备用URL, 处理国内网络SSL问题
    """
    if os.path.exists(XLS_PATH):
        print(f"数据集已存在: {XLS_PATH}")
        return

    # 创建不验证SSL的context (解决国内网络SSL兼容性问题)
    ssl_ctx = ssl.create_default_context()
    ssl_ctx.check_hostname = False
    ssl_ctx.verify_mode = ssl.CERT_NONE

    for url in DATA_URLS:
        print(f"尝试从 {url} 下载...")
        try:
            # 使用自定义SSL context下载
            req = urllib.request.Request(url, headers={
                "User-Agent": "Mozilla/5.0"
            })
            with urllib.request.urlopen(req, context=ssl_ctx, timeout=30) as response:
                with open(XLS_PATH, "wb") as f:
                    f.write(response.read())
            print(f"下载完成: {XLS_PATH} ({os.path.getsize(XLS_PATH)} bytes)")
            return
        except Exception as e:
            print(f"  失败: {e}")
            continue

    # 所有URL都失败, 尝试sklearn openml
    print("UCI下载失败, 尝试从OpenML获取...")
    try:
        from sklearn.datasets import fetch_openml
        data = fetch_openml(name="concrete", version=1, parser="auto")
        df = pd.DataFrame(data.data, columns=data.feature_names)
        df[TARGET_COLUMN] = data.target.values
        # 临时保存
        all_columns = list(data.feature_names) + [TARGET_COLUMN]
        # 确保列名匹配
        if len(data.feature_names) == 8:
            df.columns = COLUMN_NAMES + [TARGET_COLUMN]
        df.to_csv(CSV_PATH, index=False, encoding="utf-8")
        print(f"通过OpenML获取成功: {CSV_PATH} ({len(df)} 行)")
        # OpenML已生成CSV, 不需要XLS
        return
    except Exception as e2:
        print(f"OpenML也失败: {e2}")
        print("请手动下载 Concrete_Data.xls 放置到 data/ 目录")
        raise RuntimeError("所有下载方式均失败, 请检查网络连接")


def load_and_save_csv():
    """读取XLS文件并保存为CSV格式"""
    if os.path.exists(CSV_PATH):
        print(f"CSV文件已存在: {CSV_PATH}")
        df = pd.read_csv(CSV_PATH)
        return df

    download_dataset()

    # 读取Excel文件 (第一行是列标题文本, 需跳过)
    df = pd.read_excel(XLS_PATH, header=None, skiprows=1)

    # 转换所有列为数值类型, 非数值转为NaN后删除
    df = df.apply(pd.to_numeric, errors="coerce")

    # 删除包含NaN的行
    before_drop = len(df)
    df = df.dropna()
    if len(df) < before_drop:
        print(f"已删除 {before_drop - len(df)} 行包含缺失值的记录")

    # 重置索引
    df = df.reset_index(drop=True)

    # 设置列名
    all_columns = COLUMN_NAMES + [TARGET_COLUMN]
    df.columns = all_columns

    # 保存为CSV(UTF-8编码, 方便后续使用)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8")
    print(f"数据已转换为CSV: {CSV_PATH}")
    print(f"数据集大小: {df.shape[0]} 行 x {df.shape[1]} 列")

    return df


def get_data():
    """获取混凝土数据集(自动下载+缓存)

    返回值:
        df: pandas DataFrame, 包含8个特征列 + 1个目标列
    """
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
    else:
        df = load_and_save_csv()
    return df


if __name__ == "__main__":
    # 测试数据加载
    df = get_data()
    print("\n" + "=" * 50)
    print("混凝土抗压强度数据集")
    print("=" * 50)
    print(f"样本数量: {len(df)}")
    print(f"特征数量: {len(COLUMN_NAMES)}")
    print(f"\n前5条数据预览:")
    print(df.head().to_string())
    print(f"\n数据统计描述:")
    print(df.describe().to_string())
    print(f"\n缺失值检查: {df.isnull().sum().sum()} 个缺失值")
