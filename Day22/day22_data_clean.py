# -*- coding: utf-8 -*-
# ========== Day22 数据分析主线案例2：数据清洗入门（缺失值/重复值） ==========
# 教材对应：《利用Python进行数据分析》第7章 "数据清洗和准备"
# 目的：真实爬下来的数据都是"脏"的——有空值、有重复、格式乱。
#       今天学三招：找缺失(isnull) → 处理缺失(dropna/fillna) → 去掉重复(drop_duplicates)
# 当日验收标准：能把豆瓣"人数"列从乱格式清洗成正经整数

import pandas as pd                     # 数据分析核心库
import numpy as np                      # 数值库（造缺失值要用 np.nan）

# 术语先懂：
#   np.nan  = "Not a Number"（不是数字）＝ Python 里表示"这个格子是空的"
#   缺失值  = NaN；重复值 = 一模一样的行出现多次（爬虫翻页常踩的坑）

# ---------- 第1步：造一张"带脏数据"的练习表 ----------
def make_dirty():
    """模拟爬虫数据：有空值、有重复、格式脏"""
    df = pd.DataFrame({
        "书名":  ["红楼梦", "活着", "活着", None, "三体"],
        #                 ↑ 重复   ↑ 书名是空(None也会被Pandas记成NaN)
        "评分":  [9.7, 9.4, 9.4, 8.8, np.nan],
        #                              ↑ 评分缺失        ↑ 评分缺失
        "人数":  ["470091人评价", "927313人评价", "927313人评价", "无", "0人评价"],
        #          带文字没法当数字        ↑ 重复行             ↑ "无"也是脏数据
    })
    return df

# ---------- 第2步：找缺失（清洗第一步永远是"看清楚缺在哪"） ----------
def find_missing(df):
    """isnull() 地毯式排查：哪个格子是空的"""
    print("【2.1 缺失排查】df.isnull() 逐格检查：")
    print(df.isnull())                  # True=这个格子是空的，False=有内容
    print("\n按列统计缺失个数：")
    print(df.isnull().sum())            # .sum() 把每列的True加起来 = 每列缺几个
    # 一行搞定"哪里缺、缺多少"，这是清洗的标准起手式

# ---------- 第3招A：删掉缺失行 dropna ----------
def use_dropna(df):
    """dropna：整行只要有空值就删除（简单粗暴）"""
    df = df.copy()                          # copy()：复制一份再改，不动原表（好习惯！）
    df2 = df.dropna()                   # dropna() 默认删掉"任意一列有空"的行
    print("【3A dropna】删掉含空值的行后：")
    print(df2)
    print(f"行数：{len(df)} → {len(df2)}")   # 少了2行（书名None的那行、评分NaN那行）
    return df2                          # 返回干净版

# ---------- 第3招B：填空值 fillna ----------
def use_fillna(df):
    """fillna：不删，而是把空值填成一个值（数据宝贵，尽量别删）"""
    df = df.copy()                          # copy()：复制一份再改，不动原表
    # 先把"无"这种文字脏数据变成真正的空值（统一口径）
    df["人数"] = df["人数"].replace("无", np.nan)   # replace(旧值, 新值) 全列替换
    df_filled = df.fillna(0)            # fillna(0)：所有空值填成0
    print("【3B fillna】空值填0后：")
    print(df_filled)
    # 常见填空策略：fillna(0)缺啥补啥 / fillna(均值) / fillna(method="ffill")用上一行填
    return df_filled

# ---------- 第3招C：去掉重复行 drop_duplicates ----------
def use_dedup(df):
    """drop_duplicates：一模一样的行只留第一行（翻页爬虫高频踩坑）"""
    df = df.copy()                          # copy()：复制一份再改，不动原表
    df2 = df.drop_duplicates()          # 默认按"整行完全相同"去重
    print("【3C drop_duplicates】去重后：")
    print(df2)
    print(f"行数：{len(df)} → {len(df2)}（'活着'重复行被删）")
    return df2

# ---------- 第4步：真实项目实战——清洗你自己的豆瓣CSV ----------
def clean_douban():
    """把 douban_book_top250.csv 的'人数'列变成正经数字"""
    df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
    print("【4 实战】原始'人数'列（前3个）：")
    print(df["人数"].head(3))            # 你会看到 \n 换行、括号、"人评价" 混在里面

    # 清洗三步走：
    # 第1步：用正则提取"纯数字"（\d+ 匹配连续数字，去掉换行/括号/文字）
    df["人数"] = df["人数"].str.extract(r"(\d+)")
    # .str.xxx = 对一列文本批量做字符串操作（Pandas 的"字符串工具箱"）
    # extract(正则) = 从每个文本里挖出第一个匹配的片段；挖不到变成 NaN

    # 第2步：转成整数类型（文本 → 数字，清洗的终点）
    df["人数"] = df["人数"].astype(float)   # 先转float（因为可能有NaN，float能装空）
    print("\n清洗后'人数'列：")
    print(df["人数"].head(3))            # 现在都是数字了

    # 第3步：评分也转成小数（原本是字符串"9.7"）
    df["评分"] = df["评分"].astype(float)
    print("\n评分列类型:", df["评分"].dtype)   # float64 = 已经是数字

    # 统计清洗结果：有没有人数字段爬失败的（应该都是NaN，因为都能爬到）
    print("\n缺失统计：")
    print(df[["书名", "评分", "人数"]].isnull().sum())

    # 顺带去重（万一翻页爬重复了）
    before = len(df)
    df = df.drop_duplicates()
    print(f"\n去重：{before} 行 → {len(df)} 行")
    return df

# ---------- 主程序 ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 案例2：数据清洗")
    print("=" * 50)
    dirty = make_dirty()                # 造脏表
    find_missing(dirty)                 # 找缺失
    use_dropna(dirty)                   # 删行
    use_fillna(dirty)                   # 填空
    use_dedup(dirty)                    # 去重
    clean_douban()                      # 真实数据实战
    print("\n✅ 案例2完成：缺失值、重复值、格式脏——三招都拿下了！")
