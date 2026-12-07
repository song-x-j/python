# ============================================
# Day23 Pandas案例1：条件筛选 + 排序
# 读刚才爬的douban_top10.csv，做筛选和排序
# ============================================

import pandas as pd


def filter_movies():
    """
    按条件筛选电影
    比喻：df[条件]就像Excel里的筛选功能，只留下符合条件的行
    """

    # 1. 读CSV
    df = pd.read_csv("douban_top10.csv")

    # 2. 筛选评分大于9分的电影
    print("=== 评分大于9分的电影 ===")
    high_score = df[df["评分"] > 9.0]
    print(high_score)
    print()

    # 3. 筛选评价人数大于50万的电影（用&连接多个条件）
    print("=== 评价人数大于50万的电影 ===")
    hot = df[df["评价人数"] > 500000]
    print(hot)
    print()

    # 4. 按评价人数从多到少排序
    print("=== 按评价人数从高到低 ===")
    by_hot = df.sort_values(by="评价人数", ascending=False)
    print(by_hot.head(5))  # 只看前5名


if __name__ == "__main__":
    filter_movies()
