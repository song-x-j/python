# ========== Day20 主线案例2：批量数据高效插入（executemany） ==========
# 教材对应：《利用Python进行数据分析》数据库章节
# 目的：爬虫爬了 1 万本书，怎么快速入库？——单条循环 vs 批量插入，性能差几十倍
# 关键点：executemany(批量执行) + 事务一次性提交

import sqlite3                       # 数据库模块
import time                          # 计时模块（对比性能用）

# 准备数据：模拟爬虫爬回来的 1000 本书（真实爬虫里这里是解析结果列表）
books = []                           # 空列表装数据
for i in range(1000):                # 循环1000次造1000本
    books.append((f"书{i}", f"作者{i}", round(9.0 + (i % 10) * 0.1, 1)))   # (书名,作者,评分)

# ---------- 方法A：单条循环插入（慢，不推荐） ----------
conn = sqlite3.connect("books_batch.db")   # 建一个测试库
cur = conn.cursor()
cur.execute("DROP TABLE IF EXISTS books")  # 清掉旧表，保证每次运行从0开始
cur.execute("CREATE TABLE IF NOT EXISTS books (title TEXT, author TEXT, score REAL)")

t0 = time.time()                     # 记开始时间
for b in books:                      # 一条一条插入
    cur.execute("INSERT INTO books VALUES (?, ?, ?)", b)   # ? 是占位符，防注入
conn.commit()                        # 最后一次性提交
t1 = time.time()                     # 记结束时间
print(f"方法A 单条循环：{t1 - t0:.3f} 秒（1000条）")
cur.close()
conn.close()

# ---------- 方法B：executemany 批量插入（快，推荐） ----------
conn = sqlite3.connect("books_batch.db")
cur = conn.cursor()
cur.execute("DROP TABLE IF EXISTS books")  # 同样清表重来，和A公平对比
cur.execute("CREATE TABLE IF NOT EXISTS books (title TEXT, author TEXT, score REAL)")

t0 = time.time()
cur.executemany("INSERT INTO books VALUES (?, ?, ?)", books)   # 一次批量执行全部
conn.commit()                        # 事务提交（批量时尤其重要）
t1 = time.time()
print(f"方法B 批量 executemany：{t1 - t0:.3f} 秒（1000条）")

# 验证：数一下库里有多少条
cur.execute("SELECT COUNT(*) FROM books")   # COUNT(*) 统计总行数
print(f"📊 库里一共 {cur.fetchone()[0]} 条数据")
cur.close()
conn.close()

# 结论：数据量越大，方法B 的优势越明显（爬虫入库一律用 executemany）
