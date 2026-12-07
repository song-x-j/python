# ==============================================================================
# Day25 主代码：自建图书宽表 → 规范化拆三表 → 入库 → 5 个多表查询
# ------------------------------------------------------------------------------
# 【今日知识点讲解：多表关系 / 连接 / 子查询】
#
# 一、为什么要拆表（多表关系）
#   一张表又存书名、又存作者国籍、又存出版社城市，会有大量重复数据（冗余）。
#   规范做法：作者一张表、出版社一张表、图书一张表，图书表里只放两个"外键"
#   （author_id、publisher_id）指向前两张表的主键。这样作者改名只改一处。
#   - 一对多：一个作者写多本书  -> 外键放在"多"的一方（books.author_id）。
#   - 多对一：多本书归一个出版社 -> 外键同样放在 books.publisher_id。
#   - 外键 FOREIGN KEY 保证 books 里不会出现不存在的作者/出版社 ID（无孤儿记录）。
#
# 二、四种连接
#   1) INNER JOIN 内连接：只返回两边都能匹配上的行，匹配不上就被丢弃。
#   2) LEFT JOIN  左连接：以左表为准，左表的行全保留；右表匹配不上就填 NULL。
#      统计"每个分组有多少条（含数量为 0 的组）"必须用它。
#   3) RIGHT JOIN 右连接：以右表为准，和左连接镜像；换下表顺序即可互相改写。
#   4) 自连接：一张表和自己连，需要起两个别名（如 b1、b2），用于查"同表内关系"，
#      本例查"同一作者的不同作品两两配对"。
#
# 三、子查询
#   一条 SELECT 嵌在另一条里，可出现在 WHERE（作条件）、FROM（作临时表）、
#   SELECT（作字段）。本例用 WHERE rating > (SELECT AVG(rating) ...) 找高于均分的书。
#   子查询和 JOIN 常能互相改写；能用 JOIN 说清楚的优先 JOIN，和聚合值比大小用子查询更自然。
#
# 【数据源】Day25/day25_data.csv —— 本计划自建宽表，12 本中外名著；
#           不读取、不依赖豆包时期的任何旧数据文件（Day22/books_clean.csv、douban*.csv 等）。
# 【运行前】pip install pymysql pandas
# 【兼容性】Python 3.7+，未使用任何 3.8+ 语法（无海象运算符 :=）。
# ==============================================================================

# ---------- 导入第三方库：缺失时给友好提示，不直接崩溃 ----------
try:
    import pymysql  # Python 操作 MySQL 的驱动
except ImportError:
    print("缺少 pymysql，请运行：pip install pymysql")
    raise

try:
    import pandas as pd  # 用来读 CSV、做去重和映射（规范化）
except ImportError:
    print("缺少 pandas，请运行：pip install pandas")
    raise

import os  # 处理文件路径


# ---------- 数据库配置：沿用你 Day24 的连接信息，库换成 day25 ----------
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root123456",
    "charset": "utf8mb4",  # utf8mb4 才能正确存中文
}
DB_NAME = "day25"

# 本文件所在目录，用来拼出数据源 CSV 的绝对路径（不依赖运行时的工作目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "day25_data.csv")


def get_connection(database=None):
    """连接 MySQL；database 为 None 时先不指定库（建库阶段用）"""
    cfg = dict(DB_CONFIG)  # 复制一份配置，避免改动全局字典
    if database:
        cfg["database"] = database
    return pymysql.connect(**cfg)


def create_database():
    """第 1 步：建库。先用 root 连到服务器，执行 CREATE DATABASE"""
    conn = get_connection()  # 不指定库，先连到服务器
    cursor = conn.cursor()
    # IF NOT EXISTS：已存在就不报错，保证脚本可重复运行
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS %s DEFAULT CHARACTER SET utf8mb4" % DB_NAME
    )
    cursor.close()
    conn.close()
    print("[OK] 数据库 %s 已就绪" % DB_NAME)


# ---------- 建表 DDL：先建父表（作者、出版社），再建子表（图书，带外键）----------
DDL_AUTHORS = """
CREATE TABLE IF NOT EXISTS authors (
    author_id   INT PRIMARY KEY,                    -- 作者主键
    author_name VARCHAR(50) NOT NULL UNIQUE,        -- 作者名，唯一约束防止重复作者
    nationality VARCHAR(30),                        -- 国籍
    birth_year  INT                                 -- 出生年份
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

DDL_PUBLISHERS = """
CREATE TABLE IF NOT EXISTS publishers (
    publisher_id   INT PRIMARY KEY,                 -- 出版社主键
    publisher_name VARCHAR(50) NOT NULL UNIQUE,     -- 出版社名，唯一
    city           VARCHAR(30)                      -- 所在城市
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

DDL_BOOKS = """
CREATE TABLE IF NOT EXISTS books (
    book_id      INT PRIMARY KEY,                   -- 图书主键
    title        VARCHAR(100) NOT NULL,             -- 书名，非空
    author_id    INT NOT NULL,                      -- 外键：指向作者
    publisher_id INT NOT NULL,                      -- 外键：指向出版社
    rating       DECIMAL(3,1),                      -- 评分，如 9.2
    raters       INT,                               -- 评价人数
    pub_year     INT,                               -- 出版年份
    price        DECIMAL(6,1),                      -- 价格
    FOREIGN KEY (author_id)    REFERENCES authors(author_id),
    FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


def create_tables(cursor):
    """第 2 步：建三张表，顺序必须是 父表 -> 子表（子表有外键依赖父表）"""
    cursor.execute(DDL_AUTHORS)
    cursor.execute(DDL_PUBLISHERS)
    cursor.execute(DDL_BOOKS)
    print("[OK] authors / publishers / books 三张表已就绪")


def normalize(raw):
    """
    第 3 步：把宽表规范化拆成三张规范表（本日的数据建模核心）
    - authors：按作者名去重，分配连续 author_id
    - publishers：按出版社名去重，分配连续 publisher_id
    - books：用 merge 把作者名/出版社名替换成对应的 ID
    返回三个 DataFrame
    """
    # 作者表：subset 指定按 author_name 去重，保留第一个出现的该作者信息
    authors = raw[["author_name", "author_nationality", "author_birth_year"]] \
        .drop_duplicates(subset=["author_name"]) \
        .reset_index(drop=True).copy()
    authors.insert(0, "author_id", range(1, len(authors) + 1))  # 从 1 开始编号

    # 出版社表：同理，按 publisher_name 去重
    publishers = raw[["publisher_name", "publisher_city"]] \
        .drop_duplicates(subset=["publisher_name"]) \
        .reset_index(drop=True).copy()
    publishers.insert(0, "publisher_id", range(1, len(publishers) + 1))

    # 图书表：先取需要的列，再把"名字"换成"ID"
    books = raw[["book_id", "title", "author_name", "publisher_name",
                 "rating", "raters", "pub_year", "price"]].copy()
    # merge 类似于 SQL 的 JOIN：按 author_name 把 author_id 拼进来
    books = books.merge(authors[["author_id", "author_name"]], on="author_name")
    books = books.merge(publishers[["publisher_id", "publisher_name"]], on="publisher_name")
    # 只保留最终入库的列（去掉用于映射的姓名临时列）
    books = books[["book_id", "title", "author_id", "publisher_id",
                   "rating", "raters", "pub_year", "price"]]

    return authors, publishers, books


def to_records(df):
    """
    把 DataFrame 转成 list of tuple，并处理两类坑：
    1) NaN 转成 None（否则写进 MySQL 会变成字符串 'nan'）
    2) numpy 的数值标量转成 Python 原生类型（pymysql 不认 numpy.int64）
    """
    records = []
    for row in df.itertuples(index=False, name=None):
        clean = []
        for value in row:
            if pd.isna(value):            # 缺失值 -> None
                clean.append(None)
            elif hasattr(value, "item"):  # numpy 标量 -> Python 原生值
                clean.append(value.item())
            else:
                clean.append(value)
        records.append(tuple(clean))
    return records


def import_data(cursor, conn, authors, publishers, books):
    """第 4 步：先清空旧数据（保证可重复运行），再按 父表->子表 顺序插入"""
    # 删除顺序：先子表后父表，否则外键会阻止删除父表记录
    cursor.execute("DELETE FROM books")
    cursor.execute("DELETE FROM authors")
    cursor.execute("DELETE FROM publishers")

    # 用参数化 SQL（%s 占位）插入，既能防 SQL 注入也能正确处理特殊字符
    cursor.executemany(
        "INSERT INTO authors (author_id, author_name, nationality, birth_year) "
        "VALUES (%s, %s, %s, %s)", to_records(authors))
    cursor.executemany(
        "INSERT INTO publishers (publisher_id, publisher_name, city) "
        "VALUES (%s, %s, %s)", to_records(publishers))
    cursor.executemany(
        "INSERT INTO books (book_id, title, author_id, publisher_id, "
        "rating, raters, pub_year, price) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        to_records(books))
    conn.commit()  # 提交事务，数据才真正落库
    print("[OK] 数据导入完成：作者 %d / 出版社 %d / 图书 %d 条"
          % (len(authors), len(publishers), len(books)))


# ---------- 5 个多表查询（对应计划说明的知识点）----------
QUERIES = [
    ("① 内连接：每本书的完整信息（书 + 作者 + 出版社）", """
        SELECT b.title AS 书名, a.author_name AS 作者, a.nationality AS 国籍,
               p.publisher_name AS 出版社, p.city AS 城市, b.rating AS 评分
        FROM books AS b
        INNER JOIN authors AS a    ON b.author_id = a.author_id
        INNER JOIN publishers AS p ON b.publisher_id = p.publisher_id
        ORDER BY b.rating DESC
    """),
    ("② 左连接：每个出版社藏书数（含 0 本的出版社也要显示）", """
        SELECT p.publisher_name AS 出版社, COUNT(b.book_id) AS 藏书数
        FROM publishers AS p
        LEFT JOIN books AS b ON p.publisher_id = b.publisher_id
        GROUP BY p.publisher_name
        ORDER BY 藏书数 DESC
    """),
    ("③ 右连接：每本书及其出版社（演示 RIGHT JOIN 语法）", """
        SELECT p.publisher_name AS 出版社, b.title AS 书名
        FROM publishers AS p
        RIGHT JOIN books AS b ON p.publisher_id = b.publisher_id
        ORDER BY p.publisher_name
    """),
    ("④ 自连接：同一作者的不同作品两两配对", """
        SELECT a.author_name AS 作者, b1.title AS 作品1, b2.title AS 作品2
        FROM books AS b1
        JOIN books AS b2 ON b1.author_id = b2.author_id AND b1.book_id < b2.book_id
        JOIN authors AS a ON b1.author_id = a.author_id
        ORDER BY a.author_name
    """),
    ("⑤ 子查询：评分高于全站平均分的书", """
        SELECT title AS 书名, rating AS 评分
        FROM books
        WHERE rating > (SELECT AVG(rating) FROM books)
        ORDER BY rating DESC
    """),
]


def run_queries(cursor):
    """第 5 步：依次执行 5 个查询并打印结果，方便和 SQL 文件对照验证"""
    for title, sql in QUERIES:
        print("\n==== " + title + " ====")
        cursor.execute(sql)
        rows = cursor.fetchall()
        # cur.description 里是第一行的列名，取出来当表头打印
        columns = [desc[0] for desc in cursor.description]
        print(" | ".join(columns))
        for row in rows:
            print(" | ".join(str(x) for x in row))
        print("（共 %d 行）" % len(rows))


def main():
    """主流程：建库 -> 读自建 CSV -> 规范化 -> 建表 -> 导入 -> 查询"""
    print("数据源：" + CSV_PATH)
    if not os.path.exists(CSV_PATH):
        print("找不到自建数据文件，请确认 day25_data.csv 与本脚本在同一目录")
        return

    raw = pd.read_csv(CSV_PATH, encoding="utf-8-sig")  # utf-8-sig 兼容有无 BOM
    authors, publishers, books = normalize(raw)         # 规范化拆三表

    create_database()
    conn = get_connection(DB_NAME)
    cursor = conn.cursor()
    try:
        create_tables(cursor)
        import_data(cursor, conn, authors, publishers, books)
        run_queries(cursor)
    finally:
        # 无论中间是否报错，都保证连接被关闭
        cursor.close()
        conn.close()
    print("\n[DONE] Day25 多表查询全部执行完毕")


if __name__ == "__main__":
    main()
