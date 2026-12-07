# ============================================
# Day23 数据分析案例：Pandas读CSV + 基础统计
# 读刚才爬虫存的douban_top10.csv，做几个简单统计
# ============================================

import pandas as pd  # Pandas库，处理表格数据


def analyze_movies():
    """
    读CSV文件，做基础数据分析
    比喻：read_csv就是把Excel表读进Python，后面随便你怎么算
    """

    # 1. 读刚才爬虫存的CSV文件
    df = pd.read_csv("douban_top10.csv")
    print("=== 原始数据 ===")
    print(df)
    print()

    # 2. 看数据基本信息：几行几列、每列啥类型
    print("=== 数据基本信息 ===")
    df.info()
    print()

    # 3. 算平均评分、最高评分、最低评分
    print("=== 评分统计 ===")
    print(f"平均评分：{df['评分'].mean():.2f}")    # mean是平均值
    print(f"最高评分：{df['评分'].max():.2f}")    # max是最大值
    print(f"最低评分：{df['评分'].min():.2f}")    # min是最小值
    print()

    # 4. 找评分最高的那部电影
    print("=== 评分最高的电影 ===")
    best = df[df["评分"] == df["评分"].max()]
    print(best)
    print()

    # 5. 按评分从高到低排序
    print("=== 按评分从高到低排序 ===")
    sorted_df = df.sort_values(by="评分", ascending=False)
    print(sorted_df)


# 程序入口
if __name__ == "__main__":
    analyze_movies()
