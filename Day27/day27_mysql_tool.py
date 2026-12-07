# ==============================================================================
# Day27 主代码：封装数据库工具模块（pymysql 参数化查询 + 事务 + Pandas 读回）
# ------------------------------------------------------------------------------
# 【今日知识点讲解：Python ↔ MySQL 的三件大事】
#
# 一、pymysql 与参数化查询
#   pymysql 是 Python 连 MySQL 的纯 Python 驱动：connect 得连接 -> cursor 得游标
#   -> execute 执行 SQL -> fetchall 取结果 -> 关游标、关连接。
#   参数化查询：把变化的值写成占位符（MySQL 用 %s，sqlite3 用 ?），
#   真正的值通过第二个参数（必须是元组）传给 execute，由驱动负责安全填充。
#   - 防 SQL 注入：用户输入 "史记' OR '1'='1" 会被当成纯字符串，而不是 SQL 语法。
#   - 免去手动转义：中文、单引号、日期都能安全入库。
#   - 注意：占位符只能代替"值"，不能代替表名/列名；且不管什么类型都写 %s。
#   - 批量插入用 executemany(sql, [(...), (...)])，比循环 execute 快。
#
# 二、事务的提交与回滚
#   pymysql 默认 autocommit=False：execute 完必须 conn.commit() 才真正落库；
#   中途出错要 conn.rollback() 整体撤销；最后 finally 里关闭游标和连接。
#   忘了 commit 就断开连接 -> MySQL 会自动回滚未提交事务（改动丢失）。
#   批量插入的正确姿势：循环/executemany 插入 -> 最后只 commit 一次，又快又原子。
#   SQL 对照：START TRANSACTION <-> conn.begin()（或隐式开启）
#             COMMIT <-> conn.commit()；ROLLBACK <-> conn.rollback()
#
# 三、Pandas 读写 MySQL
#   pd.read_sql(sql, con=conn, params=(...)) 把查询结果直接变成 DataFrame。
#   df.to_sql(name, con, if_exists='append', index=False) 把 DataFrame 写回表。
#   if_exists: fail(默认,存在即报错) / replace(删表重建,慎用) / append(追加)。
#   index=False 避免把行索引当一列写进库。新版 pandas 推荐 SQLAlchemy engine。
#
# 【数据源】Day27/day27_data.csv —— 本计划自建 15 行图书数据；
#           不读取、不依赖豆包时期的任何旧文件（Day22/books_clean.csv、douban*.csv 等）。
# 【兼容】Python 3.7+，不使用 3.8+ 语法（无海象运算符 :=、无 f-string= 调试语法）。
# 【依赖】pymysql / pandas / sqlalchemy 缺失时给友好提示：
#         - 用标准库 sqlite3 完整演示"参数化查询 + 事务 + 读回"，保证任何环境都有产出；
#         - MySQL 部分跳过但不崩溃；pandas 缺失时读回改用标准库实现。
# ==============================================================================

import csv      # 标准库：读自建 CSV 数据源
import os       # 处理文件路径，拼出数据源绝对路径
import sqlite3  # 标准库自带的轻量数据库，用来做"无依赖"的完整演示

# 本文件所在目录，用来拼数据源 CSV 的绝对路径（不依赖运行时工作目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "day27_data.csv")

# ---------- 可选第三方库：缺失时优雅降级，不直接崩溃 ----------
try:
    import pymysql  # Python 操作 MySQL 的驱动
except ImportError:
    pymysql = None  # 置空，后面据此跳过 MySQL 部分

try:
    import pandas as pd  # 读 SQL 成 DataFrame、分组统计
except ImportError:
    pd = None  # 置空，读回改用标准库实现

# MySQL 连接配置：沿用你的连接信息，库用 day27
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root123456",
    "charset": "utf8mb4",  # utf8mb4 才能正确存中文
}
DB_NAME = "day27"

# 建表语句：book_id 主键，其他字段 NOT NULL，rating 允许为空（演示参数化传 None）
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS books (
    book_id   INT PRIMARY KEY,
    title     VARCHAR(100) NOT NULL,
    author    VARCHAR(60)  NOT NULL,
    publisher VARCHAR(80)  NOT NULL,
    category  VARCHAR(30)  NOT NULL,
    price     DECIMAL(8,2) NOT NULL,
    rating    DECIMAL(3,1),
    pub_year  INT          NOT NULL,
    stock     INT          NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

# 批量插入的参数化 SQL：占位符是 %s（MySQL/pymysql 约定），值由 executemany 传入
INSERT_SQL = """
INSERT INTO books (book_id, title, author, publisher, category, price, rating, pub_year, stock)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


# ==============================================================================
# 第一部分：通用数据库工具模块（DbTool）
# ------------------------------------------------------------------------------
# 把"连接 -> 执行 -> 提交/回滚 -> 关闭"这套重复动作封装成类，
# 以后任何项目 import 这个文件就能直接复用，这就是"封装工具模块"的意义。
# 说明：SQL 里的占位符由调用方按数据库写（pymysql 用 %s，sqlite3 用 ?），
#       本类只负责透传参数与事务控制，因此 MySQL 和 sqlite3 都能用。
# ==============================================================================
class DbTool(object):
    """极简数据库工具：参数化查询 + 事务控制 + 资源释放，MySQL/sqlite3 通用。"""

    def __init__(self, conn):
        self.conn = conn            # 保存连接对象（pymysql 或 sqlite3 的连接）
        self.cursor = conn.cursor() # 拿到游标，SQL 都靠它执行

    def execute(self, sql, params=None):
        """执行单条 SQL（参数化）。params 必须是元组或 None，不能是单个值。"""
        self.cursor.execute(sql, params or ())  # 参数为空时传空元组，避免 TypeError
        return self.cursor.rowcount             # 返回受影响行数

    def executemany(self, sql, seq_of_params):
        """批量执行：适合一键入库，一次把多行数据灌进去。"""
        self.cursor.executemany(sql, seq_of_params)
        return self.cursor.rowcount

    def query(self, sql, params=None):
        """查询并返回"字典列表"，每行是一个 dict，字段名即 key，读起来最直观。"""
        self.cursor.execute(sql, params or ())  # 参数化执行查询
        columns = [col[0] for col in self.cursor.description]  # 从游标描述里取列名
        rows = []
        for raw in self.cursor.fetchall():      # 逐行转成字典
            rows.append(dict(zip(columns, raw)))
        return rows

    def commit(self):
        """提交事务：确认本次所有改动落库（增删改后必调）。"""
        self.conn.commit()

    def rollback(self):
        """回滚事务：出错时撤销本次所有未提交的改动。"""
        self.conn.rollback()

    def close(self):
        """释放资源：先关游标再关连接。"""
        self.cursor.close()
        self.conn.close()

    # ---- 上下文管理器：支持 with DbTool(conn) as db: 自动提交/回滚/关闭 ----
    def __enter__(self):
        return self  # with 语句开始时返回工具对象本身

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:                 # with 代码块里抛了异常 -> 回滚
            self.conn.rollback()
        else:                        # 正常结束 -> 提交
            self.conn.commit()
        self.close()                 # 无论成败都释放资源
        return False                 # 不吞掉异常，让外层继续感知


def load_csv_rows():
    """读自建 CSV，返回入库用的元组列表（纯标准库，不依赖 pandas）。"""
    rows = []
    # utf-8-sig 兼容文件有无 BOM；newline='' 是 csv 模块推荐写法
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            # 字段顺序必须与 INSERT_SQL 里的占位符顺序一一对应
            rows.append((
                int(r["book_id"]), r["title"], r["author"], r["publisher"],
                r["category"], float(r["price"]), float(r["rating"]),
                int(r["pub_year"]), int(r["stock"]),
            ))
    return rows


# ==============================================================================
# 第二部分：本地演示（sqlite3，纯标准库，任何环境都能跑）
# ------------------------------------------------------------------------------
# sqlite3 是 Python 自带数据库，语法与 MySQL 高度相似，占位符用 ?。
# 用它可以在没装 pymysql 的情况下，真实练习"参数化查询 + 事务 + 读回"。
# ==============================================================================
def demo_sqlite():
    print("\n" + "=" * 68)
    print("【本地演示】用 sqlite3 学习参数化查询 + 事务 + 读回（无需 MySQL）")
    print("=" * 68)

    # 用内存数据库，演示完即消失，不污染任何文件
    conn = sqlite3.connect(":memory:")
    db = DbTool(conn)  # 注意：DbTool 是通用的，sqlite3 连接照样能封装

    # 建表：sqlite3 不支持 ENGINE/CHARSET，其余字段类型与 MySQL 版一致
    db.execute("""
        CREATE TABLE books (
            book_id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL,
            publisher TEXT NOT NULL, category TEXT NOT NULL, price REAL NOT NULL,
            rating REAL, pub_year INTEGER NOT NULL, stock INTEGER NOT NULL
        )
    """)
    rows = load_csv_rows()  # 读自建 CSV
    # 把 MySQL 的 %s 占位符换成 sqlite3 的 ?（仅这一处转换，体现两种驱动的差异）
    sqlite_insert = INSERT_SQL.replace("%s", "?")
    db.executemany(sqlite_insert, rows)  # 批量插入，一次搞定 15 行
    db.commit()                         # 提交入库！否则下一步 rollback 会把插入也一起撤销
    # 教学提醒：这正是"忘了 commit 的坑"——rollback 撤销的是"自上次 commit 以来"的所有改动，
    # 如果入库后不提交，后面的事务回滚会连初始数据一起清空。
    print("已把自建 CSV 的 %d 行数据一键入库（sqlite3 内存库）" % len(rows))

    # ---- 演示 1：参数化查询 vs 字符串拼接（SQL 注入对比）----
    print("\n--- 演示 1：参数化查询如何防 SQL 注入 ---")
    evil = "史记' OR '1'='1"  # 模拟恶意用户输入
    # 错误示范：字符串拼接，恶意输入变成 SQL 语法，把全表都查出来
    bad_sql = "SELECT * FROM books WHERE title = '" + evil + "'"
    bad_rows = db.query(bad_sql)
    print("[字符串拼接] 查出 %d 行 <- 本该只查 1 本，却泄露了整张表（注入成功）" % len(bad_rows))
    # 正确示范：参数化，恶意输入被当成纯字符串，查不到匹配项
    good_rows = db.query("SELECT * FROM books WHERE title = ?", (evil,))
    print("[参数化查询] 查出 %d 行 <- 输入被当作纯数据，注入失效（安全）" % len(good_rows))
    normal = db.query("SELECT * FROM books WHERE title = ?", ("史记",))
    print("[参数化查询] 正常查 '史记'：命中 %d 行，书名=%s" % (len(normal), normal[0]["title"]))

    # ---- 演示 2：事务提交与回滚（库存调拨）----
    print("\n--- 演示 2：事务的回滚(rollback)与提交(commit) ---")
    def stock_of(book_id):
        # Helper：查某本书库存，参数化查询
        return db.query("SELECT stock FROM books WHERE book_id = ?", (book_id,))[0]["stock"]

    before1, before2 = stock_of(1), stock_of(2)
    print("调拨前：book1 库存=%d，book2 库存=%d" % (before1, before2))

    # 场景 A：先减后加，然后回滚 -> 数据应恢复原值
    db.execute("UPDATE books SET stock = stock - 5 WHERE book_id = ?", (1,))
    db.execute("UPDATE books SET stock = stock + 5 WHERE book_id = ?", (2,))
    db.rollback()  # 关键：整体回滚，撤销上面两步
    print("场景A(ROLLBACK)后：book1=%d，book2=%d <- 恢复到调拨前，原子性生效"
          % (stock_of(1), stock_of(2)))

    # 场景 B：同样操作，但提交 -> 数据应真正改变
    db.execute("UPDATE books SET stock = stock - 5 WHERE book_id = ?", (1,))
    db.execute("UPDATE books SET stock = stock + 5 WHERE book_id = ?", (2,))
    db.commit()  # 关键：提交，改动落库
    print("场景B(COMMIT)后：book1=%d，book2=%d <- 改动已生效"
          % (stock_of(1), stock_of(2)))

    # 收尾：把库存调回原值，保证脚本可重复运行、不留脏数据
    db.execute("UPDATE books SET stock = ? WHERE book_id = ?", (before1, 1))
    db.execute("UPDATE books SET stock = ? WHERE book_id = ?", (before2, 2))
    db.commit()

    # ---- 演示 3：读回数据并分组统计（Pandas 可用则用 Pandas）----
    print("\n--- 演示 3：把查询结果读回并做分组统计 ---")
    all_rows = db.query("SELECT book_id, title, category, rating, stock FROM books")
    if pd is not None:
        # pandas 直接读 sqlite3 连接完全没问题，这是最简的 read_sql 演示
        df = pd.read_sql("SELECT * FROM books", conn)
        print("[Pandas] 读回 DataFrame 形状：%s" % (df.shape,))
        stats = df.groupby("category")["rating"].mean().round(2)  # 各书类别平均评分
        print("[Pandas] 每类平均评分：\n%s" % stats.to_string())
    else:
        # 没装 pandas 时用标准库做同样的分组统计，保证有学习产出
        buckets = {}  # key=类别, value=[评分...]
        for r in all_rows:
            full = db.query("SELECT category, rating FROM books WHERE book_id = ?", (r["book_id"],))[0]
            buckets.setdefault(full["category"], []).append(full["rating"])
        print("[标准库] 没装 pandas，改用字典分组统计每类平均评分：")
        for category, scores in buckets.items():
            print("  %s：%.2f（%d 本）" % (category, sum(scores) / len(scores), len(scores)))

    db.close()
    print("\n本地演示完成：参数化查询、事务提交/回滚、读回统计均已跑通。")


# ==============================================================================
# 第三部分：MySQL 完整闭环（需要 pymysql；pandas 可选）
# ==============================================================================
def demo_mysql():
    print("\n" + "=" * 68)
    print("【MySQL 完整闭环】一键入库 -> 参数化查询 -> 事务 -> Pandas 读回")
    print("=" * 68)

    if pymysql is None:
        print("未检测到 pymysql，跳过 MySQL 部分。想跑完整闭环请执行：pip install pymysql pandas")
        return

    # 第一步：先不指定库连上去，创建 day27 数据库（IF NOT EXISTS 保证可重复运行）
    conn = pymysql.connect(**DB_CONFIG)
    db = DbTool(conn)
    db.execute("CREATE DATABASE IF NOT EXISTS %s DEFAULT CHARSET utf8mb4" % DB_NAME)
    db.close()

    # 第二步：连接 day27 库，建表 + 一键入库
    cfg = dict(DB_CONFIG)
    cfg["database"] = DB_NAME  # 指定要操作的库
    conn = pymysql.connect(**cfg)
    db = DbTool(conn)
    db.execute(CREATE_TABLE_SQL)        # 建表（IF NOT EXISTS 不会重复建）
    rows = load_csv_rows()              # 读自建 CSV
    db.execute("DELETE FROM books")     # 清空旧数据，保证一键入库结果可复现
    count = db.executemany(INSERT_SQL, rows)  # 参数化批量插入
    db.commit()                         # 整批只提交一次：快，且要么全进要么全不进
    print("已向 MySQL 的 %s.books 一键入库 %d 行（参数化 executemany）" % (DB_NAME, count))

    # 第三步：参数化查询验证
    found = db.query("SELECT book_id, title, rating FROM books WHERE category = %s", ("计算机",))
    print("参数化查询 category='计算机'：命中 %d 本 -> %s"
          % (len(found), [r["title"] for r in found]))

    # 第四步：事务提交/回滚演示（库存调拨）
    b1 = db.query("SELECT stock FROM books WHERE book_id = %s", (1,))[0]["stock"]
    b2 = db.query("SELECT stock FROM books WHERE book_id = %s", (2,))[0]["stock"]
    try:
        db.execute("UPDATE books SET stock = stock - 3 WHERE book_id = %s", (1,))
        db.execute("UPDATE books SET stock = stock + 3 WHERE book_id = %s", (2,))
        db.rollback()  # 故意回滚，验证原子性
        now1 = db.query("SELECT stock FROM books WHERE book_id = %s", (1,))[0]["stock"]
        print("回滚后 book1 库存=%d（调拨前=%d）-> %s"
              % (now1, b1, "已恢复，原子性 OK" if now1 == b1 else "异常！"))
    except Exception as e:
        db.rollback()  # 出错必须回滚，否则连接里留着未提交事务
        print("事务出错已回滚：%s" % e)

    # 第五步：Pandas 读回 + 分组统计
    if pd is not None:
        try:
            # 说明：新版 pandas 推荐用 SQLAlchemy engine；此处用 pymysql 连接在 1.x 可用，
            # 若你的 pandas 报警告，可改用：create_engine('mysql+pymysql://...')
            df = pd.read_sql("SELECT * FROM books", conn, params=())
            print("Pandas 读回成功，数据形状：%s" % (df.shape,))
            print("各书类别平均评分：\n%s"
                  % df.groupby("category")["rating"].mean().round(2).to_string())
        except Exception as e:
            print("pandas 读回时提示（不影响入库）：%s" % e)
    else:
        print("未检测到 pandas，跳过 Pandas 读回。装好后可用 pd.read_sql 读回分析。")

    db.close()
    print("MySQL 闭环完成。")


def main():
    """程序入口：先跑无依赖的本地演示，再尝试 MySQL 完整闭环。"""
    print("=" * 68)
    print("Day27：Python ↔ MySQL —— 参数化查询 / 事务 / Pandas 读回")
    print("数据源：Day27/day27_data.csv（本计划自建，不依赖任何旧数据文件）")
    print("=" * 68)
    demo_sqlite()   # 标准库演示：任何环境都能跑
    demo_mysql()    # MySQL 完整闭环：缺依赖时友好跳过


if __name__ == "__main__":
    main()
