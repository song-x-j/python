# ========== Day20 主线案例3：数据去重逻辑（存在更新，不存在插入 = UPSERT） ==========
# 教材对应：《利用Python进行数据分析》数据库章节
# 目的：爬虫每次跑都会爬到重复数据——需求是"评分变了就更新，新书就插入"
# 关键语法：INSERT ... ON CONFLICT(主键) DO UPDATE SET ...（SQLite 3.24+ 支持）

import sqlite3                       # 数据库模块

conn = sqlite3.connect("books_upsert.db")   # 连接（没有会自动建）
cur = conn.cursor()

# 建表：title 设为主键 PRIMARY KEY —— 这是去重的关键依据（同书名只允许一条）
cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        title  TEXT PRIMARY KEY,
        author TEXT,
        score  REAL
    )
""")

# 封装成函数：upsert_book —— 有则更新，无则插入（这是爬虫入库的核心函数！）
def upsert_book(title, author, score):
    """数据去重插入：书名已存在→更新评分；不存在→插入新行"""
    cur.execute("""
        INSERT INTO books (title, author, score) VALUES (?, ?, ?)
        ON CONFLICT(title) DO UPDATE SET score = excluded.score, author = excluded.author
    """, (title, author, score))
    # 讲解：
    #   INSERT ... VALUES ...            = 尝试插入
    #   ON CONFLICT(title)               = 如果 title 主键冲突（已存在同名）
    #   DO UPDATE SET score=excluded.score = 就用"新数据"更新旧行
    #   excluded.列                      = 表示"本次想插入的新值"

# ---------- 第一次爬取：全是新书 → 全部插入 ----------
print("🕷️ 第一次爬取（全是新书）")
upsert_book("红楼梦", "曹雪芹", 9.7)
upsert_book("三体", "刘慈欣", 9.5)
upsert_book("活着", "余华", 9.3)
conn.commit()
cur.execute("SELECT COUNT(*) FROM books")
print(f"插入后总数：{cur.fetchone()[0]}（应该=3）")

# ---------- 第二次爬取：两本重复（评分有更新）+ 一本新书 → 2更新+1插入 ----------
print("\n🕷️ 第二次爬取（2本重复+1本新）")
upsert_book("红楼梦", "曹雪芹", 9.8)      # 重复：评分从9.7改成9.8 → 应该被更新
upsert_book("三体", "刘慈欣", 9.6)        # 重复：评分9.5→9.6 → 更新
upsert_book("平凡的世界", "路遥", 9.2)    # 新书 → 插入
conn.commit()

# 验证：总数应该是 4（不是 6！去重生效）
cur.execute("SELECT COUNT(*) FROM books")
print(f"去重后总数：{cur.fetchone()[0]}（应该=4，重复的没新增）")

# 验证：红楼梦的评分是否被更新成9.8
cur.execute("SELECT title, score FROM books WHERE title='红楼梦'")
print("📖 红楼梦最新评分:", cur.fetchone(), "（应该=(9.8)说明更新成功）")

# 打印全部，看最终结果
cur.execute("SELECT * FROM books ORDER BY score DESC")
print("\n最终库存：")
for row in cur.fetchall():
    print("  ", row)

cur.close()
conn.close()
# 一句话总结：ON CONFLICT + DO UPDATE = 爬虫去重入库的标准写法，Day27 对接MySQL时同样适用
