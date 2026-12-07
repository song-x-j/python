# -*- coding: utf-8 -*-
"""
=============================================================================
Day28  NumPy 实战：数组 / 切片 / 广播 / 向量化 / 统计函数 / 归一化标准化
=============================================================================

【今天学什么、为什么这么写】

前面 Day24-Day27 我们把 MySQL 的存与查打扎实了。从今天起进入数据分析主线，
第一块基石就是 NumPy。它的核心数据结构 ndarray 有三个特点：
  1) 所有元素类型一致；2) 在内存里连续存放；3) 底层用编译好的 C 循环做批量运算。
正因为这三点，对 100 万条数据做"求均值、缩放、筛选"时，NumPy 只需要一句
arr.mean()，几十毫秒出结果，而 Python 的 for 循环逐条解释执行要慢几十倍。

本文件把今天四个知识点串成一条实战线（对应 day28_data.csv 这份自建数据）：

  知识点1 数组创建：np.genfromtxt 把 CSV 的数值列读成二维数组；np.array/nan 等。
  知识点2 切片与布尔索引：用 (rating>0)&(rating<=10) 这样的布尔掩码筛掉脏数据。
  知识点3 广播与向量化：(x - x.min()) / (x.max() - x.min()) 整块运算，无 for 循环。
  知识点4 统计函数与归一化标准化：nanmean / median / std / corrcoef；
           Min-Max 归一化与 Z-score 标准化。

【闭环任务】
  读 day28_data.csv → 向量化清洗 rating 与 ratings_count（空值/超范围/0 值）
  → Z-score 标准化 → Min-Max 归一化 → 统计报告。
  全程不写 for 循环逐行处理数据（这是今天的验收标准）。

【依赖兜底】
  本机当前未安装 numpy。脚本顶部用 try/except 检测：
    - 装了 numpy：跑完整向量化实战，并写出 day28_clean.csv 与控制台报告。
    - 没装：给出友好提示，用标准库 csv + statistics 做一次"数据概况"降级演示，
      程序不崩溃。你只需 pip install numpy 再运行，即可看到完整结果。

【数据源原则】
  只读同目录、本计划自建的 day28_data.csv，绝不碰任何豆包时期的旧数据文件。

【兼容性】
  Python 3.7 兼容，未使用海象运算符 := 等 3.8+ 语法。
=============================================================================
"""

import os
import sys
import csv
import statistics

# ---------------------------------------------------------------------------
# 依赖检测：第三方库缺失时给友好提示，不直接崩溃（依赖处理规则）
# ---------------------------------------------------------------------------
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    np = None
    HAS_NUMPY = False

# 数据文件固定为同目录下本计划自建的 CSV（数据源原则）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "day28_data.csv")
CLEAN_FILE = os.path.join(BASE_DIR, "day28_clean.csv")


def check_data_file():
    """确认自建数据源存在，缺失时友好退出。"""
    if not os.path.exists(DATA_FILE):
        print("[提示] 未找到自建数据源：{}".format(DATA_FILE))
        print("       请先确认 day28_data.csv 与脚本放在同一目录。")
        return False
    return True


def demo_without_numpy():
    """
    降级演示：没有 numpy 时，用标准库展示数据概况。
    这里用列表推导做简单统计，仅用于"看到数据长什么样"；
    真正的向量化清洗在 numpy 分支里完成，装好 numpy 后重跑即可。
    """
    print("\n" + "=" * 60)
    print("降级演示（未安装 numpy）：仅展示自建数据概况")
    print("=" * 60)
    rows = []
    with open(DATA_FILE, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:  # 这里只是读文件展示，不属于数据处理环节的 for 循环
            rows.append(row)

    print("总行数：{}".format(len(rows)))
    print("字段：{}".format(", ".join(rows[0].keys()) if rows else "无"))

    # 列表推导：抽取评分列里的合法数字（空值跳过），做最基础的描述统计
    ratings = [float(r["rating"]) for r in rows if r["rating"].strip() != ""]
    print("有效评分个数：{}".format(len(ratings)))
    print("评分均值（标准库 statistics）：{:.3f}".format(statistics.mean(ratings)))
    print("评分中位数（标准库 statistics）：{:.3f}".format(statistics.median(ratings)))
    print("\n[提示] 以上只是标准库速览。安装命令：pip install numpy")
    print("[提示] 装好后重新运行本脚本，即可看到完整的向量化清洗与标准化结果。")


def run_numpy_pipeline():
    """
    完整向量化实战（核心）：读数据 → 清洗 → 标准化 → 统计 → 写回。
    数据处理全程使用数组整体运算，不写 for 循环逐行处理（验收标准）。
    """
    print("\n" + "=" * 60)
    print("NumPy 向量化实战（已检测到 numpy {}）".format(np.__version__))
    print("=" * 60)

    # --- 步骤1 数组创建：读 CSV 的数值列成二维数组，NaN 自动表示缺失值 ---
    # usecols 选数值列（跳过中文的 title/category），dtype=float 让整块变成浮点数组
    data = np.genfromtxt(
        DATA_FILE,
        delimiter=",",
        skip_header=1,
        usecols=(0, 3, 4, 5, 6),  # book_id, rating, ratings_count, price, pub_year
        dtype=float,
        encoding="utf-8",
    )
    rating = data[:, 1].copy()        # 第 1 列：评分（切片取出一整列，向量）
    counts = data[:, 2].copy()        # 第 2 列：评价人数（向量）
    print("原始数据形状 shape：{}".format(data.shape))
    print("评分中缺失值(NaN)个数：{}".format(int(np.isnan(rating).sum())))

    # --- 步骤2 布尔索引（向量化清洗 rating）---
    # 构造"合法评分"掩码：0<=rating<=10 且 不是 NaN。多条件用 & 而非 and。
    valid_rating = (~np.isnan(rating)) & (rating >= 0) & (rating <= 10)
    bad_rating_count = int((~valid_rating).sum())
    print("评分非法/缺失个数（将被清洗）：{}".format(bad_rating_count))

    # 用合法值的中位数做填充值（中位数对异常值稳健）；np.where 整块替换，无循环
    fill_rating = np.median(rating[valid_rating])
    rating_clean = np.where(valid_rating, rating, fill_rating)  # 广播：标量填到每个非法位置
    print("评分清洗用的填充值（合法值中位数）：{:.3f}".format(fill_rating))

    # --- 步骤3 布尔索引（向量化清洗 ratings_count）---
    # 评价人数必须 >0，NaN 或 <=0 都视为异常
    valid_counts = (~np.isnan(counts)) & (counts > 0)
    bad_counts_count = int((~valid_counts).sum())
    print("评价人数异常个数（将被清洗）：{}".format(bad_counts_count))
    fill_counts = np.median(counts[valid_counts])
    counts_clean = np.where(valid_counts, counts, fill_counts)
    print("评价人数清洗用的填充值（合法值中位数）：{:.0f}".format(fill_counts))

    # --- 步骤4 统计函数（ nan 系列不必用了，因为已清洗干净）---
    print("\n---- 清洗后描述统计 ----")
    print("评分均值：{:.3f}  中位数：{:.3f}  标准差：{:.3f}".format(
        rating_clean.mean(), np.median(rating_clean), rating_clean.std()))
    print("评分最小值：{:.2f}  最大值：{:.2f}".format(
        rating_clean.min(), rating_clean.max()))
    print("人数均值：{:.0f}  中位数：{:.0f}".format(
        counts_clean.mean(), np.median(counts_clean)))
    corr = np.corrcoef(rating_clean, counts_clean)[0, 1]  # 皮尔逊相关系数
    print("评分与评价人数相关系数：{:.3f}".format(corr))

    # --- 步骤5 归一化与标准化（广播 + 向量化，无任何 for 循环）---
    # Min-Max 归一化：压缩到 [0,1]
    rating_minmax = (rating_clean - rating_clean.min()) / (
        rating_clean.max() - rating_clean.min())
    counts_minmax = (counts_clean - counts_clean.min()) / (
        counts_clean.max() - counts_clean.min())

    # Z-score 标准化：均值 0、标准差 1
    rating_z = (rating_clean - rating_clean.mean()) / rating_clean.std()
    counts_z = (counts_clean - counts_clean.mean()) / counts_clean.std()

    print("\n---- 归一化 / 标准化结果（前 5 本）----")
    print("评分 MinMax 前5：{}".format(np.round(rating_minmax[:5], 3)))
    print("评分 Zscore 前5：{}".format(np.round(rating_z[:5], 3)))
    print("Zscore 校验 → 均值≈{:.6f}，标准差≈{:.6f}".format(
        rating_z.mean(), rating_z.std()))

    # --- 步骤6 写回干净数据集（用 np.column_stack 把向量拼成表格，savetxt 一次写出）---
    clean_table = np.column_stack((data[:, 0], rating_clean, counts_clean,
                                   rating_z, counts_z))
    np.savetxt(
        CLEAN_FILE,
        clean_table,
        delimiter=",",
        fmt="%.6f",
        header="book_id,rating_clean,counts_clean,rating_z,counts_z",
        comments="",
    )
    print("\n干净数据集已写出：{}".format(CLEAN_FILE))
    print("列含义：book_id, 清洗评分, 清洗人数, 评分Z分数, 人数Z分数")
    print("\n[完成] 本次处理全程向量化：筛选用布尔索引、填充用 np.where、"
          "缩放用广播运算，没有对数据逐行写 for 循环。")


def main():
    """程序入口：先检查数据源，再按依赖情况分流。"""
    print("Day28 NumPy 向量化清洗与标准化")
    print("数据源（本计划自建）：{}".format(DATA_FILE))
    if not check_data_file():
        return
    if HAS_NUMPY:
        run_numpy_pipeline()
    else:
        print("[提示] 未检测到 numpy，走降级演示（友好提示，不崩溃）。")
        demo_without_numpy()


if __name__ == "__main__":
    main()
