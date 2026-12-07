# ==============================================================================
# Day26 主代码：事务 ACID 演示 + 索引 + EXPLAIN 对比 + 视图封装
# ------------------------------------------------------------------------------
# 【今日知识点讲解：事务 / 索引 / EXPLAIN / 视图】
#
# 一、事务与 ACID
#   事务是一组"要么全做、要么全不做"的 SQL 操作（最典型是转账）。
#   - A 原子性：事务是最小的原子单位，中途出错会 ROLLBACK 回到起点。
#   - C 一致性：事务前后数据完整性不被破坏（如库存不能为负）。
#   - I 隔离性：并发事务互不干扰（MySQL 默认隔离级别：可重复读）。
#   - D 持久性：一旦 COMMIT，改动永久保存（靠 redo log）。
#   控制语句：START TRANSACTION 开始 -> 一堆 SQL -> COMMIT 提交 / ROLLBACK 回滚。
#   注意：只有 InnoDB 引擎支持事务；MySQL 默认 autocommit=1（每条立即生效）。
#   本例用"库存调拨"演示：book1 库存 -n、book2 库存 +n；出错就整体回滚。
#
# 二、索引（加快查询的数据结构，InnoDB 用 B+ 树）
#   类比书的目录：没有目录要逐页翻（全表扫描），有目录能直接定位。
#   - 普通索引 INDEX：纯加速；唯一索引 UNIQUE：值不能重复；主键自动建索引。
#   - 组合索引遵循"最左前缀原则"；全文索引本计划不涉及。
#   取舍：索引加速 WHERE/JOIN/ORDER BY，但占空间、拖慢 INSERT/UPDATE/DELETE。
#   所以只给高频查询、区分度高的列建索引（本例给 title / pub_year / category 建）。
#
# 三、EXPLAIN（看优化器到底有没有走索引）
#   把 EXPLAIN 放在 SELECT 前，返回执行计划而非结果。重点看：
#   - type：访问类型，ALL=全表扫描（最差），ref/range=走了索引（较好）。
#   - key：实际用到的索引名；NULL 表示没用索引。
#   - rows：预计扫描行数，越小越好。
#   对比方法：同一条查询，建索引前 EXPLAIN 一次、建后再 EXPLAIN 一次，看三列变化。
#   小表优化器可能故意不用索引（觉得全表更快），这是正常现象。
#
# 四、视图 VIEW（虚拟表，只存 SELECT 定义、不存数据）
#   CREATE VIEW v AS SELECT ...；之后可像普通表一样 SELECT * FROM v。
#   价值：简化复杂查询、统一统计口径、隐藏敏感字段。
#   含 GROUP/AVG/DISTINCT 的视图通常只读，不能对其 UPDATE。
#
# 【数据源】Day26/day26_data.csv —— 本计划自建 60 行图书数据；
#           不读取、不依赖豆包时期的任何旧文件（Day22/books_clean.csv、douban*.csv 等）。
# 【兼容】Python 3.7+，不使用 3.8+ 语法（无海象运算符 :=）。
# 【依赖】pandas / pymysql 缺失时给友好提示：
#         - 数据库部分会跳过；
#         - 但"本地索引原理演示"用纯标准库实现，任何环境都能跑，保证有学习产出。
# ==============================================================================

import csv      # 标准库：读 CSV（本地演示用，不依赖 pandas）
import os       # 处理文件路径

# 本文件所在目录，用来拼出数据源 CSV 的绝对路径（不依赖运行时工作目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "day26_data.csv")

# ---------- 可选第三方库：缺失时优雅降级，不直接崩溃 ----------
try:
    import pymysql  # Python 操作 MySQL 的驱动
except ImportError:
    pymysql = None  # 置空，后面据此跳过数据库部分

try:
    import pandas as pd  # 读 CSV、批量入库
except ImportError:
    pd = None  # 置空

# 数据库配置：沿用你的连接信息，库换成 day26
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root123456",
    "charset": "utf8mb4",  # utf8mb4 才能正确存中文
}
DB_NAME = "day26"


# ==============================================================================
# 第一部分：本地索引原理演示（纯标准库，任何环境都能跑）
# ==============================================================================
def local_index_demo():
    """
    不连数据库，用字典模拟"哈希索引"，直观对比：
      - 全表扫描：逐行比对，平均要查 N/2 次、最坏 N 次。
      - 索引查找：先花 O(N) 建一次字典，之后每次查找 O(1)。
    这就是"索引为什么快"的核心：用一点空间和建索引的时间，换查询的极速。
    """
    print("\n" + "=" * 64)
    print("【本地演示】索引原理：全表扫描 vs 字典索引（不依赖数据库）")
    print("=" * 64)

    rows = []  # 用标准库 csv 读取自建数据源
    # utf-8-sig 兼容文件有无 BOM；newline='' 是 csv 模块推荐写法
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    print("已读取自建数据 %d 行（数据源：%s）" % (len(rows), os.path.basename(CSV_PATH)))

    target = "算法导论"  # 要查找的书名

    # ---- 方式一：全表扫描，逐行比对 ----
    scan_count = 0
    found_scan = None
    for row in rows:                       # 一行行遍历
        scan_count += 1                    # 每看一行，计数 +1
        if row["title"] == target:
            found_scan = row
            break                          # 找到就停（这里目标在第 1 行，故只查 1 次）
    print("[全表扫描] 命中=%s，比较了 %d 行" % (found_scan is not None, scan_count))
    # 说明：本例目标恰好排第 1 行，所以很快；最坏情况要比较全部 60 行。
    print("  -> 最坏情况要比较 %d 行（目标在最后一行时），复杂度 O(n)" % len(rows))

    # ---- 方式二：先建"索引"（字典），再查找 ----
    # 建索引本身要遍历一次全表（O(n)），但这只做一次；之后每次查询都是 O(1)。
    index = {}
    for row in rows:
        index[row["title"]] = row           # 以书名为 key 建立映射（类似唯一索引）
    found_idx = index.get(target)           # 一次哈希定位，无需逐行比对
    print("[字典索引] 命中=%s，查找 1 次即可定位（建索引 %d 条只做一次）"
          % (found_idx is not None, len(index)))
    print("  -> 单次查询复杂度 O(1)；数据库 B+ 树索引是 O(log n)，思想相同：先排好序再快速定位")

    if found_idx:
        print("  查到的记录：id=%s, 作者=%s, 评分=%s, 库存=%s"
              % (found_idx["book_id"], found_idx["author"],
                 found_idx["rating"], found_idx["stock"]))
    print("小结：索引用'空间 + 建索引时间'，换来'查询速度'；这就是今天 EXPLAIN 要验证的东西。")


# ==============================================================================
# 第二部分：数据库闭环（事务 / 索引 / EXPLAIN / 视图）
# ==============================================================================
DDL_BOOKS = """
CREATE TABLE IF NOT EXISTS books (
    book_id   INT PRIMARY KEY,                       -- 主键（InnoDB 自动建主键索引）
    title     VARCHAR(100) NOT NULL,                 -- 书名
    author    VARCHAR(60),                           -- 作者
    publisher VARCHAR(50),                           -- 出版社
    pub_year  INT,                                   -- 出版年份（后面建索引）
    rating    DECIMAL(3,1),                          -- 评分
    raters    INT,                                   -- 评价人数
    price     DECIMAL(7,1),                          -- 价格
    category  VARCHAR(20),                           -- 类别（后面建索引）
    stock     INT NOT NULL DEFAULT 0                 -- 库存（事务演示用）
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4             -- InnoDB 才支持事务
"""

# 建索引的语句：给高频查询字段建普通索引
INDEX_STATEMENTS = [
    "CREATE INDEX idx_title ON books(title)",        # 按书名精确查找
    "CREATE INDEX idx_pub_year ON books(pub_year)",  # 按年份范围筛选
    "CREATE INDEX idx_category ON books(category)",  # 按类别分组统计
]

# 用于 EXPLAIN 对比的同一条查询（建索引前后各跑一次）
EXPLAIN_SQL = "EXPLAIN SELECT * FROM books WHERE title = '算法导论'"

# 视图定义：一个筛选型、一个聚合统计型
VIEW_STATEMENTS = [
    # 高分图书视图：只保留评分 >= 9 的书
    """CREATE OR REPLACE VIEW v_high_rating AS
       SELECT book_id, title, rating, category
       FROM books WHERE rating >= 9.0""",
    # 出版社统计视图：分组算藏书数与平均分（带聚合的视图通常只读）
    """CREATE OR REPLACE VIEW v_publisher_stats AS
       SELECT publisher,
              COUNT(*) AS book_count,
              ROUND(AVG(rating), 2) AS avg_rating
       FROM books GROUP BY publisher""",
]


def get_connection(database=None):
    """连接 MySQL；database 为 None 时先不指定库（建库阶段用）"""
    cfg = dict(DB_CONFIG)
    if database:
        cfg["database"] = database
    return pymysql.connect(**cfg)


def ensure_database():
    """建库：先连到服务器执行 CREATE DATABASE，再连到新库"""
    conn = get_connection()
    cursor = conn.cursor()
    # IF NOT EXISTS 保证脚本可重复运行不报错
    cursor.execute("CREATE DATABASE IF NOT EXISTS %s DEFAULT CHARACTER SET utf8mb4" % DB_NAME)
    cursor.close()
    conn.close()
    print("[OK] 数据库 %s 已就绪" % DB_NAME)


def load_records():
    """用 pandas 读自建 CSV，转成可直接 executemany 的元组列表"""
    raw = pd.read_csv(CSV_PATH, encoding="utf-8-sig")  # utf-8-sig 兼容有无 BOM
    records = []
    for row in raw.itertuples(index=False, name=None):
        clean = []
        for value in row:
            # numpy 的数值标量（如 numpy.int64）pymysql 不认，转成 Python 原生类型
            if hasattr(value, "item"):
                clean.append(value.item())
            else:
                clean.append(value)
        records.append(tuple(clean))
    return records


def import_data(cursor, conn, records):
    """清空旧数据后重新导入（保证脚本可重复运行）"""
    cursor.execute("DELETE FROM books")  # 清空表，避免重复导入(old 数据)
    cursor.executemany(
        "INSERT INTO books (book_id, title, author, publisher, pub_year, "
        "rating, raters, price, category, stock) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        records)
    conn.commit()  # 提交，数据才真正落库
    print("[OK] 自建数据导入完成：%d 行" % len(records))


def demo_transaction(cursor, conn):
    """
    事务演示：库存调拨 book_id=1 减 5、book_id=2 加 5。
    第一段正常 COMMIT；第二段故意制造"库存不足"错误并执行 ROLLBACK，
    验证原子性——回滚后两本书库存都应恢复原值。
    """
    print("\n" + "-" * 64)
    print("【事务演示】ACID 之原子性：COMMIT vs ROLLBACK")
    print("-" * 64)

    cursor.execute("SELECT stock FROM books WHERE book_id = 1")
    s1_before = cursor.fetchone()[0]
    cursor.execute("SELECT stock FROM books WHERE book_id = 2")
    s2_before = cursor.fetchone()[0]
    print("调拨前：book1 库存=%d，book2 库存=%d" % (s1_before, s2_before))

    # ---- 场景一：正常提交 ----
    conn.begin()  # 等价于 START TRANSACTION，开启事务
    try:
        cursor.execute("UPDATE books SET stock = stock - 5 WHERE book_id = 1")  # 扣减
        cursor.execute("UPDATE books SET stock = stock + 5 WHERE book_id = 2")  # 增加
        conn.commit()  # 提交：两步改动一起生效
        print("[场景1 COMMIT] 已提交，调拨生效")
    except Exception as exc:  # 捕获异常，出错就回滚（原子性）
        conn.rollback()
        print("[场景1] 出错已回滚：%s" % exc)

    # ---- 场景二：模拟出错，回滚 ----
    conn.begin()  # 再次开启事务
    try:
        cursor.execute("UPDATE books SET stock = stock - 5 WHERE book_id = 1")  # 先扣 book1
        # 故意制造错误：把 book2 的库存减到"负数"是不允许的（模拟业务校验失败）
        cursor.execute("UPDATE books SET stock = -999 WHERE book_id = 2")       # 制造异常状态
        raise ValueError("模拟：业务校验失败，库存不能为负！")  # 主动抛错，模拟中途出问题
    except Exception as exc:
        conn.rollback()  # 关键：回滚，撤销本事务内所有改动
        print("[场景2 ROLLBACK] 触发异常 -> %s；已回滚，本次改动全部撤销" % exc)

    cursor.execute("SELECT stock FROM books WHERE book_id = 1")
    s1_after = cursor.fetchone()[0]
    cursor.execute("SELECT stock FROM books WHERE book_id = 2")
    s2_after = cursor.fetchone()[0]
    print("回滚后：book1 库存=%d，book2 库存=%d" % (s1_after, s2_after))
    # 场景二回滚后，库存应等于"场景一提交后"的值：book1=s1_before-5, book2=s2_before+5
    expected1 = s1_before - 5
    expected2 = s2_before + 5
    if s1_after == expected1 and s2_after == expected2:
        print("[验证通过] 回滚后库存 = 场景一提交后的值，事务原子性生效 ✔")
    else:
        print("[提示] 库存与预期不符，请检查上面的 SQL（预期 %d / %d）" % (expected1, expected2))


def drop_index_if_exists(cursor, index_name):
    """删除索引；若索引不存在则忽略（MySQL 的 DROP INDEX 对不存在的索引会报错）"""
    try:
        cursor.execute("DROP INDEX %s ON books" % index_name)
    except Exception:
        # 索引不存在时会走到这里，属于正常情况，直接忽略
        pass


def ensure_indexes(cursor, conn):
    """建索引：先 DROP 再 CREATE，保证可重复运行；已存在则忽略报错"""
    print("\n" + "-" * 64)
    print("【索引】给高频查询字段建普通索引")
    print("-" * 64)
    for stmt in INDEX_STATEMENTS:
        index_name = stmt.split()[2]  # 从语句里取出索引名，如 idx_title
        drop_index_if_exists(cursor, index_name)  # 先删旧索引（不存在也不报错）
        cursor.execute(stmt)
        print("[OK] 已建索引：%s" % index_name)
    conn.commit()


def show_explain(cursor, label):
    """执行 EXPLAIN 并打印关键列（type/key/rows），对比索引前后"""
    print("\n【EXPLAIN %s】查询：%s" % (label, EXPLAIN_SQL.replace("EXPLAIN ", "")))
    cursor.execute(EXPLAIN_SQL)
    row = cursor.fetchone()
    # EXPLAIN 返回的列顺序：id, select_type, table, partitions, type,
    # possible_keys, key, key_len, ref, rows, filtered, Extra
    print("  type（访问类型）           = %s   <- ALL 为全表扫描；ref/range 为走索引"
          % row[4])
    print("  possible_keys（可能索引）  = %s" % row[5])
    print("  key（实际用到索引）        = %s   <- NULL 表示没用索引" % row[6])
    print("  rows（预计扫描行数）       = %s   <- 越小越好" % row[9])
    print("  Extra（附加信息）          = %s" % row[11])


def demo_explain(cursor, conn):
    """索引效果对比：先删索引看全表扫描，再建索引看走索引"""
    print("\n" + "-" * 64)
    print("【EXPLAIN 对比】同一条查询，索引前后执行计划的变化")
    print("-" * 64)
    # --- 建索引前：删掉三个索引，强制全表扫描 ---
    for stmt in INDEX_STATEMENTS:
        drop_index_if_exists(cursor, stmt.split()[2])
    show_explain(cursor, "① 建索引前（无索引）")

    # --- 建索引后：重新建上，再看执行计划 ---
    ensure_indexes(cursor, conn)
    show_explain(cursor, "② 建索引后（有 idx_title）")
    print("对比要点：type 从 ALL 变 ref、key 从 NULL 变 idx_title、rows 大幅下降 => 索引生效、查询提速")


def create_views(cursor, conn):
    """创建两个视图并查询，体验'封装统计'的便利"""
    print("\n" + "-" * 64)
    print("【视图】把复杂查询封装成虚拟表")
    print("-" * 64)
    for stmt in VIEW_STATEMENTS:
        cursor.execute(stmt)
    conn.commit()
    print("[OK] 视图 v_high_rating / v_publisher_stats 已创建")

    cursor.execute("SELECT COUNT(*) FROM v_high_rating")
    print("v_high_rating（评分>=9 的高分书）共 %d 本" % cursor.fetchone()[0])

    cursor.execute("SELECT * FROM v_publisher_stats ORDER BY book_count DESC LIMIT 5")
    print("v_publisher_stats 藏书数 Top5（出版社 | 藏书数 | 平均分）：")
    for row in cursor.fetchall():
        print("  %s | %s | %s" % (row[0], row[1], row[2]))


def main():
    print("=" * 64)
    print("Day26：事务 ACID / 索引 / EXPLAIN / 视图 闭环实战")
    print("=" * 64)

    # 数据源检查：只读本计划自建的 CSV，绝不碰任何豆包旧文件
    if not os.path.exists(CSV_PATH):
        print("找不到自建数据文件：" + CSV_PATH)
        print("请确认 day26_data.csv 与本脚本在同一目录。")
        return

    # 第一部分：本地索引原理演示（纯标准库，永远能跑）
    local_index_demo()

    # 第二部分：数据库闭环（依赖 pymysql / pandas）
    if pymysql is None or pd is None:
        print("\n[跳过数据库闭环] 未安装 pymysql 或 pandas。")
        print("如需完整运行，请执行：pip install pymysql pandas")
        print("上面的本地索引演示已能帮你理解今天的核心原理。")
        return

    ensure_database()
    conn = get_connection(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("DROP TABLE IF EXISTS books")  # 重建表，保证索引状态干净
        cursor.execute(DDL_BOOKS)
        print("[OK] books 表已就绪（InnoDB）")

        records = load_records()
        import_data(cursor, conn, records)

        demo_transaction(cursor, conn)  # 事务
        demo_explain(cursor, conn)      # EXPLAIN（内部会建索引）
        create_views(cursor, conn)      # 视图
    finally:
        # 无论是否报错，都保证连接被关闭
        cursor.close()
        conn.close()
    print("\n[DONE] Day26 数据库闭环全部执行完毕")


if __name__ == "__main__":
    main()
