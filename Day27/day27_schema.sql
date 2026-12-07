-- ==============================================================================
-- Day27 SQL：Python ↔ MySQL 配套脚本（建库 / 建表 / 事务 / 查询）
-- ------------------------------------------------------------------------------
-- 【知识点讲解】
-- 今天的主角虽然是 Python，但所有操作最终都是 SQL。这个文件把脚本里用到的
-- SQL 集中起来，方便你在 DataGrip 里逐条跑、逐条看懂。
--
-- 1. 参数化查询：SQL 里变化的值在 Python 代码里写成 %s 占位符，由 pymysql
--    的 execute(sql, (值,)) 填进去。SQL 文件里出现的都是"填好值"的示例，
--    真正防注入的写法在 day27_mysql_tool.py 里（那里用 ?/%s + 参数元组）。
--    记住：占位符只能代替"值"，不能代替表名、列名。
--
-- 2. 事务：START TRANSACTION 开启 -> 一堆 UPDATE/INSERT -> COMMIT 提交 /
--    ROLLBACK 回滚。对应 Python 里的 conn.commit() / conn.rollback()。
--    MySQL 里只有 InnoDB 引擎支持事务，所以建表要写 ENGINE=InnoDB。
--
-- 3. Pandas 读回：pd.read_sql("SELECT ...", conn) 把下面这些查询结果变成
--    DataFrame。SQL 写得越规整（字段起别名、过滤条件清晰），读回来越好分析。
--
-- 【数据源】数据由 Python 读 Day27/day27_data.csv 自建入库；
--           不读取、不依赖豆包时期的任何旧数据文件。
-- ==============================================================================

-- ---------- 1. 建库 ----------
CREATE DATABASE IF NOT EXISTS day27 DEFAULT CHARSET utf8mb4;
USE day27;

-- ---------- 2. 建表（InnoDB 支持事务，utf8mb4 存中文） ----------
DROP TABLE IF EXISTS books;
CREATE TABLE books (
    book_id   INT PRIMARY KEY COMMENT '图书编号（主键）',
    title     VARCHAR(100) NOT NULL COMMENT '书名',
    author    VARCHAR(60)  NOT NULL COMMENT '作者',
    publisher VARCHAR(80)  NOT NULL COMMENT '出版社',
    category  VARCHAR(30)  NOT NULL COMMENT '类别',
    price     DECIMAL(8,2) NOT NULL COMMENT '定价',
    rating    DECIMAL(3,1) COMMENT '评分（可为空）',
    pub_year  INT          NOT NULL COMMENT '出版年份',
    stock     INT          NOT NULL DEFAULT 0 COMMENT '库存'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='图书表（Day27 自建数据）';

-- 说明：上面的 DROP + CREATE 只在这份 SQL 手动执行时重建表；
--       Python 脚本用的是 CREATE TABLE IF NOT EXISTS + DELETE + 批量 INSERT，
--       保证重复运行不会把表结构删掉，只是刷新数据。

-- ---------- 3. 数据从哪来 ----------
-- 15 行数据由 day27_mysql_tool.py 读自建 CSV 后，用参数化 SQL 一键入库：
--   INSERT INTO books (book_id, title, ...) VALUES (%s, %s, ...)
-- 这里不再手写 INSERT，避免与脚本里的数据不一致。

-- ---------- 4. 参数化查询示例（下面值已填好，Python 里用占位符） ----------
-- Python 写法：cursor.execute("SELECT ... WHERE category = %s", ("计算机",))
SELECT book_id, title, rating FROM books WHERE category = '计算机';

-- 模糊查询：LIKE 常配合参数化，Python 里传 ("%Python%",)
SELECT title, author FROM books WHERE title LIKE '%Python%';

-- 多条件参数化：Python 里传 ("计算机", 2018)
SELECT title, rating FROM books WHERE category = '计算机' AND pub_year >= 2018;

-- ---------- 5. 事务演示：库存调拨（对应 Python 的 commit / rollback） ----------
-- 场景 A：提交（两笔更新都生效）
START TRANSACTION;
UPDATE books SET stock = stock - 3 WHERE book_id = 1;   -- 书1 库存减 3
UPDATE books SET stock = stock + 3 WHERE book_id = 2;   -- 书2 库存加 3
COMMIT;                                                -- 提交：两笔一起生效
SELECT book_id, stock FROM books WHERE book_id IN (1, 2);  -- 验证已变化

-- 场景 B：回滚（两笔更新都撤销，数据回到起点）
START TRANSACTION;
UPDATE books SET stock = stock - 5 WHERE book_id = 1;
UPDATE books SET stock = stock + 5 WHERE book_id = 2;
ROLLBACK;                                              -- 回滚：两笔都撤销
SELECT book_id, stock FROM books WHERE book_id IN (1, 2);  -- 验证已恢复

-- ---------- 6. 为 Pandas 读回准备的规整查询 ----------
-- 这条查询结果会被 pd.read_sql() 直接读成 DataFrame，再做 groupby 分析
SELECT book_id, title, category, price, rating, pub_year, stock FROM books;

-- 统计口径示例：每个类别的藏书数、平均评分（后面 Pandas 里复现同样结果）
SELECT category,
       COUNT(*) AS book_count,
       ROUND(AVG(rating), 2) AS avg_rating
FROM books
GROUP BY category
ORDER BY avg_rating DESC;
