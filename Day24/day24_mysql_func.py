# ============================================================
# Day24 主代码：清洗豆瓣数据 → 建规范表 → 入库 → 函数查询
# 知识点：MySQL 约束 + 内置函数；Python 侧用 pymysql 参数化操作
# 数据源：Day24/book_data.csv（本计划自建数据源，27 本中外名著）
# 运行前：pip install pymysql pandas
# ============================================================

# ---------- 导入库 ----------
# try/except：如果没装库，给出友好提示而不是直接崩溃
try:
    import pymysql          # Python 连 MySQL 的库
except ImportError:
    print("缺少 pymysql，请运行：pip install pymysql")
    raise

try:
    import pandas as pd     # 数据清洗用的库
except ImportError:
    print("缺少 pandas，请运行：pip install pandas")
    raise

import os                   # 处理文件路径
import re                   # 正则，用来从字符串里抠数字


# ---------- 数据库配置 ----------
# 沿用你 Day23 的连接信息，库换成 day24（由代码自动创建）
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root123456",
    "charset": "utf8mb4",
}


def get_connection(database=None):
    """
    连接 MySQL，返回连接对象
    database 参数：要连的库名，None 表示先不指定库（建库时用）
    """
    cfg = dict(DB_CONFIG)
    if database:
        cfg["database"] = database
    return pymysql.connect(**cfg)


def create_database():
    """第1步：建库。用 root 连上服务器，执行 CREATE DATABASE"""
    conn = get_connection()               # 不指定库，先连到服务器
    cursor = conn.cursor()
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS day24 "
        "DEFAULT CHARACTER SET utf8mb4"   # utf8mb4 才能存中文和 emoji
    )
    cursor.close()
    conn.close()
    print("[OK] 数据库 day24 已就绪")


def create_tables(cursor):
    """
    第2步：建表（带约束）
    这里用 SQL 语句建表，和 day24_books_schema.sql 内容一致。
    写在 Python 里是为了让脚本一键跑通，不用手动开 DataGrip。
    """
    # 出版社表：父表，name 唯一
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS publisher (
            id   INT AUTO_INCREMENT,
            name VARCHAR(100) NOT NULL,
            PRIMARY KEY (id),
            UNIQUE KEY uk_name (name)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # 图书表：子表，带外键 + 检查约束
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id           INT AUTO_INCREMENT,
            title        VARCHAR(200) NOT NULL,
            author       VARCHAR(100),
            rating       DECIMAL(3,1),
            raters       INT,
            price        DECIMAL(10,2),
            pub_year     INT,
            pub_date     DATE,
            publisher_id INT,
            created_at   DATETIME DEFAULT NOW(),
            PRIMARY KEY (id),
            CONSTRAINT fk_publisher FOREIGN KEY (publisher_id)
                REFERENCES publisher(id),
            CONSTRAINT ck_rating CHECK (rating >= 0 AND rating <= 10)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)
    print("[OK] publisher / books 两张表已就绪")


def clean_data(csv_path):
    """
    第3步：清洗 CSV 数据
    今天的主角是 MySQL 函数，但入库前数据得先干净——重复的事在 Python 里顺手做掉
    返回：清洗后的 DataFrame
    """
    # utf-8-sig 能去掉文件开头的 BOM 标记（否则第一列列名会多个奇怪字符）
    df = pd.read_csv(csv_path, encoding="utf-8-sig")

    # 评价人数字段形如 "470091人评价"，用正则抠出纯数字
    df["评价人数"] = df["评价人数"].astype(str).apply(
        lambda s: int(re.sub(r"\D", "", s) or 0)   # \D 匹配非数字，全部删掉
    )

    # 评分、价格转成数值，转失败的填 0
    df["评分"] = pd.to_numeric(df["评分"], errors="coerce").fillna(0)
    df["价格"] = pd.to_numeric(df["价格"], errors="coerce").fillna(0)

    # 出版年份只留数字年份，如 "1982-3" → 1982（3.7 兼容写法）
    def extract_year(s):
        m = re.search(r"\d{4}", s)
        return int(m.group()) if m else 0
    df["出版年份"] = df["出版年份"].astype(str).apply(extract_year)

    # 出版日期转成标准日期格式，转不了的留空（NaT）
    df["出版日期"] = pd.to_datetime(df["出版日期"], errors="coerce")

    # 作者 / 出版社为空的填个占位值，避免非空约束报错
    df["作者"] = df["作者"].fillna("未知作者")
    df["出版社"] = df["出版社"].fillna("未知出版社")

    print("[OK] 清洗完成，共 %d 条数据" % len(df))
    return df


def import_data(cursor, conn, df):
    """
    第4步：把清洗后的数据导入 MySQL
    要点1：先插出版社（父表），拿到每家出版社的 id
    要点2：再插图书（子表），带上对应的 publisher_id
    要点3：用参数化查询（%s 占位），防止 SQL 注入，也自动处理引号
    """
    # 4.1 出版社去重后逐个插入，用 INSERT IGNORE 避免重复违反唯一约束
    publishers = df["出版社"].unique()
    for name in publishers:
        cursor.execute(
            "INSERT IGNORE INTO publisher (name) VALUES (%s)", (name,)
        )
    conn.commit()

    # 4.2 查回出版社名 → id 的映射，供图书表当外键用
    cursor.execute("SELECT id, name FROM publisher")
    pub_map = {name: pid for pid, name in cursor.fetchall()}

    # 4.3 插入图书，一条一条 insert（练习用，数据量小足够）
    count = 0
    for _, row in df.iterrows():
        pub_date = (row["出版日期"].strftime("%Y-%m-%d")
                    if pd.notna(row["出版日期"]) else None)
        cursor.execute(
            """INSERT IGNORE INTO books
               (title, author, rating, raters, price, pub_year, pub_date, publisher_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                row["书名"],
                row["作者"],
                float(row["评分"]),
                int(row["评价人数"]),
                float(row["价格"]),
                int(row["出版年份"]),
                pub_date,
                pub_map.get(row["出版社"]),
            )
        )
        count += 1
    conn.commit()   # 必须提交，数据才真正写进数据库
    print("[OK] 已导入 %d 本图书" % count)


def query_with_functions(cursor):
    """
    第5步：用 SQL 内置函数查询（今天的核心知识点）
    函数写在 SQL 里，让数据库直接算好再返回，比取回 Python 再算更高效
    """
    print("\n" + "=" * 50)
    print("【函数查询1】CONCAT 拼接书名和作者")
    cursor.execute("SELECT CONCAT('《', title, '》 作者：', author) FROM books LIMIT 3")
    for row in cursor.fetchall():
        print("  ", row[0])

    print("\n【函数查询2】ROUND + AVG 算平均分（保留2位）")
    cursor.execute("SELECT ROUND(AVG(rating), 2), COUNT(*) FROM books")
    avg, cnt = cursor.fetchone()
    print("   平均评分 %s，共 %s 本" % (avg, cnt))

    print("\n【函数查询3】评分分档统计（CASE 表达式）")
    cursor.execute("""
        SELECT CASE WHEN rating >= 9.0 THEN '9分以上'
                    WHEN rating >= 8.0 THEN '8-9分'
                    ELSE '8分以下' END AS level,
               COUNT(*) FROM books GROUP BY level
    """)
    for level, cnt in cursor.fetchall():
        print("   %s：%s 本" % (level, cnt))

    print("\n【函数查询4】YEAR 按出版年份统计（取前5个年份）")
    cursor.execute("""
        SELECT YEAR(pub_date), COUNT(*)
        FROM books WHERE pub_date IS NOT NULL
        GROUP BY YEAR(pub_date) ORDER BY YEAR(pub_date) DESC LIMIT 5
    """)
    for year, cnt in cursor.fetchall():
        print("   %s 年：%s 本" % (year, cnt))

    print("\n【函数查询5】DATE_FORMAT 中文日期 + JOIN 查出版社")
    cursor.execute("""
        SELECT b.title, DATE_FORMAT(b.pub_date, '%Y年%m月'), p.name
        FROM books b JOIN publisher p ON b.publisher_id = p.id
        WHERE b.pub_date IS NOT NULL LIMIT 3
    """)
    for title, date_cn, pub in cursor.fetchall():
        print("   《%s》 %s 出版，出版社：%s" % (title, date_cn, pub))
    print("=" * 50)


def main():
    """主流程：建库 → 建表 → 清洗 → 入库 → 函数查询"""
    # 找 CSV 路径：和本脚本同一个文件夹里的 book_data.csv（自建数据源）
    base = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base, "book_data.csv")

    create_database()

    # 连到 day24 库，建表 + 导入 + 查询
    conn = get_connection("day24")
    cursor = conn.cursor()
    create_tables(cursor)
    df = clean_data(csv_path)
    import_data(cursor, conn, df)
    query_with_functions(cursor)

    cursor.close()
    conn.close()
    print("\n[DONE] Day24 全部完成！打开 DataGrip 刷新 day24 库就能看到数据。")


# Python 惯例：只有直接运行本文件时才执行 main()
if __name__ == "__main__":
    main()
