-- =============================================================
-- Day29 · Pandas 基础配套 MySQL 建表脚本
-- =============================================================
-- 知识点讲解（打开文件就能学）：
-- 1. 这张表对应的是 day29_pandas_basics.py 清洗后的 day29_clean.csv，
--    也就是"CSV 自建数据 -> Pandas 清洗 -> MySQL 入库"闭环中的入库环节。
-- 2. 为什么用 InnoDB：它支持事务和外键（Day26 学过 ACID），后续做批量入库
--    时可以用 COMMIT / ROLLBACK 保证一批数据要么全进、要么全不进。
-- 3. 为什么用 utf8mb4 而不是 utf8：utf8mb4 才是真正的 UTF-8，能存书名里的
--    中文书名号、作者名里的间隔号"·"，以及未来可能出现的 emoji。
-- 4. 主键选 book_id 而不是 title：书名可能重复（比如不同版本的《三体》），
--    book_id 是业务唯一标识，正好对应 Pandas 里 drop_duplicates 的 subset。
-- 5. DECIMAL(3,2) 表示总共 3 位数字、其中 2 位小数，即 9.30 这样的评分；
--    不要用 FLOAT 存金额/评分，浮点误差会让 DECIMAL 更精确的对比失去意义。
-- 6. CHECK 约束把"评分 0~10、评价人数 >0、出版年合理"这些清洗规则固化到
--    数据库层。即使有人绕过 Python 直接写库，也写不进脏数据。
--    （MySQL 8.0.16+ 才真正执行 CHECK；低版本会解析但忽略，Python 清洗仍要保留。）
-- 7. CREATE TABLE IF NOT EXISTS 体现"不覆盖"精神：重复执行本脚本不会
--    报错、也不会删掉已有表和数据。
-- =============================================================

CREATE DATABASE IF NOT EXISTS day29_study
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE day29_study;

CREATE TABLE IF NOT EXISTS book_clean (
    book_id      VARCHAR(20)   NOT NULL COMMENT '图书业务主键，对应 Pandas 去重用的 book_id',
    title        VARCHAR(100)  NOT NULL COMMENT '书名',
    author       VARCHAR(50)   DEFAULT NULL COMMENT '作者，缺失值已用众数填充',
    publisher    VARCHAR(50)   DEFAULT NULL COMMENT '出版社，缺失值已用众数填充',
    category     VARCHAR(30)   DEFAULT NULL COMMENT '分类，字符串已 strip 去空格',
    pub_year     INT           DEFAULT NULL COMMENT '出版年份，由字符串转换而来',
    rating       DECIMAL(3,2)  DEFAULT NULL COMMENT '评分，0~10，非法值已处理',
    counts       INT           DEFAULT NULL COMMENT '评价人数，已去掉千分位逗号',
    price        DECIMAL(8,2)  DEFAULT NULL COMMENT '价格，已去掉"元"字',
    rating_level VARCHAR(10)   DEFAULT NULL COMMENT '衍生列：优秀/中等/待提升',
    created_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    PRIMARY KEY (book_id),
    CONSTRAINT chk_rating CHECK (rating >= 0 AND rating <= 10),
    CONSTRAINT chk_counts CHECK (counts > 0),
    CONSTRAINT chk_year   CHECK (pub_year >= 1900 AND pub_year <= 2026)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COMMENT='Day29 Pandas 基础清洗后的图书数据表';

-- -------------------------------------------------------------
-- 入库写法示例（由 Python 的 pymysql 参数化执行，不要手工拼字符串）：
--   INSERT INTO book_clean
--     (book_id, title, author, publisher, category, pub_year,
--      rating, counts, price, rating_level)
--   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
--   ON DUPLICATE KEY UPDATE
--     rating = VALUES(rating), counts = VALUES(counts);
-- 说明：%s 是 pymysql 的参数占位符，不是字符串格式化；
--      参数化可以防止 SQL 注入，ON DUPLICATE KEY UPDATE 让重复运行脚本时
--      更新已有记录而不是报错（Day27 已学过这套写法）。
-- -------------------------------------------------------------

-- 常用验收查询：入库后跑一遍，确认清洗结果和 Pandas 输出一致
-- 1. 总行数与空值检查
SELECT COUNT(*) AS total_rows,
       SUM(rating IS NULL) AS null_rating,
       SUM(counts IS NULL) AS null_counts
FROM book_clean;

-- 2. 评分等级分布（对应报告里的分组统计）
SELECT rating_level, COUNT(*) AS book_num, ROUND(AVG(rating), 2) AS avg_rating
FROM book_clean
GROUP BY rating_level
ORDER BY avg_rating DESC;

-- 3. 评分最高的 5 本（对应 Pandas 的 sort_values + head）
SELECT title, rating, category
FROM book_clean
ORDER BY rating DESC
LIMIT 5;
