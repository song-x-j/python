# -*- coding: utf-8 -*-
# ========== Day22 数据分析主线案例3：字段格式转换（字符串→数字→日期） ==========
# 教材对应：《利用Python进行数据分析》第7章 "数据转换" 部分
# 目的：爬虫拿到的字段全是字符串（"28.00元"、"1982-3"），
#       分析前必须转成 数字/日期，否则没法排序没法算
# 当日验收标准：能从"作者"混合串里拆出 作者/出版社/年份/价格 四个干净字段

import pandas as pd                     # 数据分析核心库

# 先看真实数据的"坑"：作者列是一串大杂烩，而且格式不统一！
#   "曹雪芹 / 人民文学出版社 / 1982-3 / 59.70元"   ← 4段：作者/出版社/年份/价格
#   "[英] J·K·罗琳 / 苏农 / 人民文学出版社 / 2008-12" ← 5段：作者/译者/出版社/年份（没价格！）
# 结论：不能靠"固定第几段"，得用正则"按特征找"——这正是真实清洗的样子

# ---------- 第1步：先用 split 看"坑"长什么样 ----------
def see_the_pit():
    """演示 split 拆分的局限：列数不一致，错位就全乱"""
    df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
    parts = df["作者"].str.split(" / ", expand=True)
    # .str.split(" / ", expand=True)：按" / "切开，每段一列
    # expand=True 的坑：有几段就建几列，最多5列；短的行后面全是NaN
    print("【1 坑展示】split后前3行（注意列数不一样）：")
    print(parts.head(3))
    print("总列数:", parts.shape[1], "（最多5段，有的书带译者）")
    return df

# ---------- 第2步：正则精确提取（稳，不受格式变化影响） ----------
def extract_fields(df):
    """用 .str.extract 按"特征"抓字段：含元的是价格、4位年-月是年份"""
    # extract(正则) 的用法：从每个文本里抓"第一个符合模式"的片段，抓不到=NaN
    # r"([\d.]+元)" ：\d=数字，[\d.]+=一坨数字和小数点，"元"结尾 → "59.70元"
    df["价格"] = df["作者"].str.extract(r"([\d.]+元)")
    # r"(\d{4}-\d{1,2})" ：\d{4}=4位年，-，\d{1,2}=1~2位月 → "1982-3"
    df["出版年份"] = df["作者"].str.extract(r"(\d{4}-\d{1,2})")
    # 作者 = 第一段（斜杠前面的开头部分，用 split 取第0段最稳）
    df["作者名"] = df["作者"].str.split(" / ").str[0]
    # 出版社 = "年份前面那段"：模式 = 斜杠 + 任意非斜杠内容 + 斜杠 + 4位年-月
    #   [^/]+?  ：非斜杠字符，+?=非贪婪（尽量短，正好是出版社名）
    df["出版社"] = df["作者"].str.extract(r"/\s*([^/]+?)\s*/\s*\d{4}-\d{1,2}")

    print("\n【2 正则提取】关键列预览：")
    print(df[["书名", "作者名", "出版社", "出版年份", "价格"]].head(5))
    return df

# ---------- 第3步：字符串 → 数字（价格） ----------
def to_number(df):
    """把'59.70元'变成 59.70 的 float"""
    df["价格"] = df["价格"].str.replace("元", "")   # .str.replace(旧,新)：删掉"元"
    df["价格"] = df["价格"].astype(flozat)           # astype(float)：整列转小数
    print("\n【3 价格转数字】")
    print(df["价格"].head(3), "  类型:", df["价格"].dtype)   # float64
    print("有价格的书:", df["价格"].notna().sum(), "/", len(df))   # 没价格的是NaN
    print("最高价:", df["价格"].max())                # 转数字后能 .max() 了
    return df

# ---------- 第4步：字符串 → 日期（出版年份） ----------
def to_date(df):
    """把'1982-3'变成真正的日期类型（Timestamp），之后能算年龄、能排序"""
    df["出版日期"] = pd.to_datetime(df["出版年份"], format="%Y-%m", errors="coerce")
    # pd.to_datetime(一列)：按 format 解析成日期；%Y=4位年 %m=月
    # errors="coerce"：格式怪的就填NaN（coerce=强制），不崩程序
    print("\n【4 年份转日期】")
    print(df["出版日期"].head(3))
    print("最早出版:", df["出版日期"].min())          # 日期类型才能比大小
    print("这本书出版距今:", 2026 - df["出版日期"].min().year, "年")
    return df

# ---------- 第5步：字符串 → 整数/小数（评分、作者清理） ----------
def more_converts(df):
    """作者名去掉括号和'清'字、评分转小数"""
    df["作者名"] = df["作者名"].str.replace(r"[()清]", "", regex=True)
    # r"[()清]" = 正则字符集：匹配 左括号/右括号/清 任一，全删掉（regex=True=当正则用）
    df["评分"] = df["评分"].astype(float)            # "9.7" → 9.7
    print("\n【5 其他转换】")
    print("作者名清理示例:", df["作者名"].head(3).tolist())
    print("评分类型:", df["评分"].dtype)
    return df

# ---------- 第6步：存成干净的新表 ----------
def save_clean(df):
    """df.to_csv 把整理好的表存成新文件（清洗的终点=能复用）"""
    df.to_csv("D:/pythonProject/Day22/books_clean.csv", index=False)
    # index=False：不把行号写进文件（否则多一列 0,1,2...）
    print("\n【6 已保存】D:\\pythonProject\\Day22\\books_clean.csv")
    print("新表列:", list(df.columns))

# ---------- 主程序 ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 案例3：字段格式转换")
    print("=" * 50)
    see_the_pit()                       # 第1步：看坑（格式不统一）
    df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
    df = extract_fields(df)             # 第2步：正则精确提取
    df = to_number(df)                  # 第3步：价格变数字
    df = to_date(df)                    # 第4步：年份变日期
    df = more_converts(df)              # 第5步：作者清理+评分转小数
    save_clean(df)                      # 第6步：存新CSV
    print("\n✅ 案例3完成：真实数据的'格式不统一'坑，用正则拆平了！")
