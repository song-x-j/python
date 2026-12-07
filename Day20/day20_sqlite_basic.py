# ========== Day20 主线案例1：SQLite 基础（建表、增删改查） ==========
# 教材对应：《利用Python进行数据分析》数据库章节
# 目的：把数据从 CSV/JSON 升级到数据库——能查询、能更新、能删、能存十万条不卡
# 注意：sqlite3 是 Python 内置模块，不用安装，直接用

import sqlite3                       # 导入 sqlite3 模块（Python 自带的数据库工具）

# 1️⃣ 连接数据库：没有 books.db 会自动创建（就像新建一个 Excel 文件）
conn = sqlite3.connect("books.db")   # 得到一个数据库连接对象 conn
cur = conn.cursor()                  # cursor 游标：用来执行 SQL 语句的"手"

# 2️⃣ 建表：先 DROP 旧表（避免上次运行留下的数据导致主键冲突），再 CREATE 新建
#    title 设为主键 PRIMARY KEY（不允许重复）；score 用 REAL 小数类型
#    注意：SQL 里不能写 # 注释，解释都写在 SQL 外面
cur.execute("DROP TABLE IF EXISTS books")   # 删掉旧表（演示用；真实项目别这么干，会丢数据）
cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        title  TEXT PRIMARY KEY,
        author TEXT,
        score  REAL
    )
""")
print("✅ 表 books 已创建")

# 3️⃣ 插入（C 增）：INSERT INTO 表(列) VALUES(值)
cur.execute("INSERT INTO books VALUES ('红楼梦', '曹雪芹', 9.7)")
cur.execute("INSERT INTO books VALUES ('三体', '刘慈欣', 9.5)")
cur.execute("INSERT INTO books VALUES ('活着', '余华', 9.3)")
conn.commit()                        # 提交事务：不 commit 数据不会真正写进文件
print("✅ 插入 3 本书")

# 4️⃣ 查询（R 查）：SELECT 列 FROM 表 WHERE 条件
cur.execute("SELECT * FROM books")   # * 表示所有列
rows = cur.fetchall()                # fetchall() 拿到所有查询结果（列表套元组）
print("📖 全部书:", rows)

# 条件查询：WHERE + 比较（复习：数据库里也能筛选数据）
cur.execute("SELECT title FROM books WHERE score >= 9.5")
high = cur.fetchall()
print("⭐ 评分>=9.5 的书:", high)

# 排序查询：ORDER BY 按列排序 DESC 从大到小
cur.execute("SELECT title, score FROM books ORDER BY score DESC")
ranked = cur.fetchall()
print("🏆 按评分降序:", ranked)

# 5️⃣ 更新（U 改）：UPDATE 表 SET 列=新值 WHERE 定位哪一行
cur.execute("UPDATE books SET score = 9.6 WHERE title = '三体'")
conn.comit()                        # 改完记得提交
cur.execute("SELECT * FROM books WHERE title='三体'")
print("✏️ 改分后三体:", cur.fetchall())

# 6️⃣ 删除（D 删）：DELETE FROM 表 WHERE 定位哪一行
cur.execute("DELETE FROM books WHERE title = '活着'")
conn.commit()
cur.execute("SELECT * FROM books")
print("🗑️ 删除活着后剩:", cur.fetchall())

# 7️⃣ 关闭连接：用完要关，释放资源
cur.close()                          # 先关游标
conn.close()                         # 再关连接
print("\n✅ 数据库已关闭")
