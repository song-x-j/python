# -*- coding: utf-8 -*-
# ========== Day22 数据分析主线案例1：Pandas 基础（DataFrame 的创建与读取） ==========
# 教材对应：《利用Python进行数据分析》第5章 "Pandas入门"
# 目的：搞懂 Pandas 最核心的数据结构 DataFrame（表格），
#       会从 字典/列表 创建它，会从 CSV 和 SQLite 数据库读取它
# 当日验收标准：能把自己的豆瓣图书 CSV 读进 DataFrame，并看懂基本信息

# ---------- 第0步：import 与术语 ----------
import pandas as pd          # pandas 是数据分析核心库（"表格操作系统"）
                             # 惯例缩写为 pd（就像 numpy 缩写 np）
import sqlite3               # sqlite3 是 Python 内置的轻量数据库库（Day20 学过）

# 先认识核心概念：
#   DataFrame = 一张"二维表格"（有行有列），像 Excel 的一个 Sheet
#   行叫 index（索引），列叫 columns（列名），格子里的数据叫 Series（一列）
#   比喻：DataFrame 是一本"成绩册"，每行是一个学生，每列是一门课的成绩

# ---------- 第1步：从"字典"创建 DataFrame（列名→一列数据） ----------
def make_by_dict():
    """演示方式1：字典的每个键=列名，值=整列数据"""
    data = {                            # 一个普通字典
        "姓名": ["sb", "周慧玲", "张三"],   # "姓名"列：3个值
        "Python成绩": [95, 88, 76],          # "Python成绩"列
        "C语言成绩": [82, 91, 69],           # "C语言成绩"列
    }
    df = pd.DataFrame(data)             # pd.DataFrame(字典) → 自动变成表格
    print("【方式1】字典创建：")
    print(df)                           # 直接打印就是一张漂亮的表
    print("列名:", list(df.columns))     # .columns 取出所有列名（转list好看）
    print("索引:", list(df.index))       # .index 取出所有行号（默认0,1,2）
    return df

# ---------- 第2步：从"列表的列表"创建（行优先） ----------
def make_by_list():
    """演示方式2：外层列表=每行，内层列表=这一行的各列值"""
    rows = [                            # 3行
        ["陈兴宇", 95, 82],              # 第1行
        ["周慧玲", 88, 91],              # 第2行
        ["张三", 76, 69],                # 第3行
    ]
    df = pd.DataFrame(rows, columns=["姓名", "Python成绩", "C语言成绩"])
    # columns=参数：给每一列起名字（不给的话默认 0,1,2）
    print("\n【方式2】列表创建：")
    print(df)
    return df

# ---------- 第3步：快速"看"一张表的四大招 ----------
def explore(df):
    """学会先看表再动手：head/tail/info/describe 四件套"""
    print("\n【查看工具】")
    print(">>> df.head(2) 只看前2行：")
    print(df.head(2))                   # .head(n) 看前n行（默认5），防止刷屏
    print(">>> df.info() 表的基本信息：")
    print(df.info())                    # 显示行数、每列类型、有没有空值
    print(">>> df.describe() 数值列的统计：")
    print(df.describe())                # 只有数字 列参与：均值/最值/分位数
    # describe 的 count 是"有效个数"——如果小于总行数，说明有缺失值（下节课）

# ---------- 第4步：读取真实 CSV（你自己的豆瓣图书 Top250！） ----------
def read_csv():
    """用 pd.read_csv 读你 Day17 爬的豆瓣图书数据"""
    df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
    # pd.read_csv(路径)：把 CSV 读成 DataFrame（第一行自动变成列名）
    # 注意：这里路径用了正斜杠 /，Windows 也能认（比反斜杠省心）
    print("\n【真d实数据】douban_book_top250.csv：")
    print("形状:", df.shape)             # .shape 返回(行数, 列数)，爬了几行就是几（如75行×5列）
    print("列名:", list(df.columns))     # 书名/作者/评分/人数/封面
    print(df.head(3))                   # 看前3行长什么样
    print("评分列的类型:", df["评分"].dtype)  # 一列的类型（object=文本，后面要转数字）
    return df

# ---------- 第5步：读取 SQLite 数r据库（把 Day20 的知识接上） ----------
def read_sqlite():
    """演示 pd.read_sql：数据库表 → DataFrame"""
    conn = sqlite3.connect("D:/pythonProject/bilibili.db")   # 连上 Day20 的数据库
    # sqlite3.connect(路径)：不存在会新建，存在就打开；conn=连接对象
    conn.execute("CREATE TABLE IF NOT EXISTS demo_tb (name TEXT, score INT)")
    # execute(一条SQL)：执行建表语句（IF NOT EXISTS=没有才建，防重复报错）
    conn.execute("INSERT INTO demo_tb VALUES ('陈兴宇', 95)")   # 插1行
    conn.execute("INSERT INTO demo_tb VALUES ('周慧玲', 88)")   # 再插1行
    conn.commit()                       # 提交事务：让改动真正写进文件
    df = pd.read_sql("SELECT * FROM demo_tb", conn)   # 关键：SQL查询结果直接变表格
    print("\n【数据库读取】bilibili.db 的 demo_tb 表：")
    print(df)
    conn.close()                        # 用完关闭连接（好习惯）
    return df

# ---------- 第6步：主程序（把上面的函数按顺序跑一遍） ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 案例1：Pandas 基础")
    print("=" * 50)
    df1 = make_by_dict()                # 字典创建
    df2 = make_by_list()                # 列表创建
    explore(df1)                        # 四件套看表
    df3 = read_csv()                    # 读你自己的豆瓣CSV
    df4 = read_sqlite()                 # 读SQLite数据库

    # 小结：今天会的本事 = 造表（dict/list）+ 读表（CSV/SQL）+ 看表（head/info/describe）
    print("\n✅ 案例1完成：你已经能用 Pandas 把自己的爬虫数据装进表格了！")
