-- ==============================================================================
-- Day25 SQL：多表关系 / 四种连接 / 子查询（数据由本计划自建，day25_data.csv）
-- ------------------------------------------------------------------------------
-- 【知识点讲解】
-- 1) 多表关系：把宽表拆成 authors（作者）、publishers（出版社）、books（图书）三张表。
--    books 里只存 author_id、publisher_id 两个外键，指向父表主键，消除冗余、
--    并由数据库保证"不出现不存在的作者/出版社"。
-- 2) 内连接 INNER JOIN：只返回三表都能匹配上的行。
-- 3) 左连接 LEFT JOIN：保留左表全部行，右表匹配不到就填 NULL；
--    统计"每个出版社的书数（含 0）"必须用它。右连接 RIGHT JOIN 与之镜像。
-- 4) 自连接：books 表和自己连，起别名 b1、b2，查"同作者的不同作品两两配对"。
-- 5) 子查询：WHERE rating > (SELECT AVG(rating) FROM books)，把聚合结果当条件。
--
-- 【怎么用】在 DataGrip 里连接 localhost:3306（root/root123456），
--   直接执行本文件：先建库建表并插入自建数据，再逐个运行下面的查询。
--   本文件与 day25_mysql_joins.py 连的是同一个 day25 库，数据一致。
-- ==============================================================================

-- ---------- 第 0 步：建库并切换 ----------
CREATE DATABASE IF NOT EXISTS day25 DEFAULT CHARACTER SET utf8mb4;
USE day25;

-- ---------- 第 1 步：建表（先删子表再删父表，避免外键阻挡）----------
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS publishers;

-- 父表：作者
CREATE TABLE authors (
    author_id   INT PRIMARY KEY,                    -- 主键
    author_name VARCHAR(50) NOT NULL UNIQUE,        -- 唯一，防止重复作者
    nationality VARCHAR(30),                        -- 国籍
    birth_year  INT                                 -- 出生年份
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 父表：出版社
CREATE TABLE publishers (
    publisher_id   INT PRIMARY KEY,                 -- 主键
    publisher_name VARCHAR(50) NOT NULL UNIQUE,     -- 唯一
    city           VARCHAR(30)                      -- 城市
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 子表：图书（带两个外键）
CREATE TABLE books (
    book_id      INT PRIMARY KEY,
    title        VARCHAR(100) NOT NULL,
    author_id    INT NOT NULL,
    publisher_id INT NOT NULL,
    rating       DECIMAL(3,1),                      -- 评分 0~10
    raters       INT,                               -- 评价人数
    pub_year     INT,                               -- 出版年份
    price        DECIMAL(6,1),                      -- 价格
    FOREIGN KEY (author_id)    REFERENCES authors(author_id),
    FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------- 第 2 步：插入自建数据（与 day25_data.csv 内容一致）----------
INSERT INTO authors (author_id, author_name, nationality, birth_year) VALUES
 (1, '鲁迅', '中国', 1881),
 (2, '老舍', '中国', 1899),
 (3, '钱钟书', '中国', 1910),
 (4, '加西亚·马尔克斯', '哥伦比亚', 1927),
 (5, '列夫·托尔斯泰', '俄国', 1828),
 (6, '余华', '中国', 1960);

INSERT INTO publishers (publisher_id, publisher_name, city) VALUES
 (1, '人民文学出版社', '北京'),
 (2, '三联书店', '北京'),
 (3, '上海译文出版社', '上海'),
 (4, '作家出版社', '北京');

INSERT INTO books (book_id, title, author_id, publisher_id, rating, raters, pub_year, price) VALUES
 (1,  '呐喊',          1, 1, 9.2,  85000, 1981, 25.0),
 (2,  '彷徨',          1, 1, 8.9,  42000, 1983, 22.0),
 (3,  '骆驼祥子',      2, 1, 9.1, 120000, 1987, 28.0),
 (4,  '四世同堂',      2, 2, 8.8,  56000, 1990, 35.0),
 (5,  '围城',          3, 2, 9.0,  98000, 1991, 30.0),
 (6,  '写在人生边上',  3, 2, 8.5,  31000, 1994, 20.0),
 (7,  '百年孤独',      4, 3, 9.3, 150000, 2011, 39.8),
 (8,  '霍乱时期的爱情',4, 3, 8.7,  67000, 2012, 36.0),
 (9,  '战争与和平',    5, 3, 9.4,  78000, 2015, 68.0),
 (10, '安娜·卡列尼娜', 5, 3, 9.0,  64000, 2016, 58.0),
 (11, '活着',          6, 4, 9.4, 210000, 2012, 28.0),
 (12, '许三观卖血记',  6, 4, 9.1,  89000, 2013, 26.0);

-- ==============================================================================
-- 第 3 步：5 个多表查询（核心练习）
-- ==============================================================================

-- ① 内连接：每本书的完整信息（书名 + 作者 + 国籍 + 出版社 + 城市 + 评分）
-- 三张表通过外键一一对应，用别名 b/a/p 简化书写
SELECT b.title AS 书名, a.author_name AS 作者, a.nationality AS 国籍,
       p.publisher_name AS 出版社, p.city AS 城市, b.rating AS 评分
FROM books AS b
INNER JOIN authors AS a    ON b.author_id = a.author_id
INNER JOIN publishers AS p ON b.publisher_id = p.publisher_id
ORDER BY b.rating DESC;

-- ② 左连接：每个出版社藏书数（即使某出版社 0 本也要显示，COUNT 得到 0）
-- 注意 COUNT(b.book_id) 而不是 COUNT(*)：左连接空行用 * 会错误地算成 1
SELECT p.publisher_name AS 出版社, COUNT(b.book_id) AS 藏书数
FROM publishers AS p
LEFT JOIN books AS b ON p.publisher_id = b.publisher_id
GROUP BY p.publisher_name
ORDER BY 藏书数 DESC;

-- ③ 右连接：每本书及其出版社（演示 RIGHT JOIN 语法）
-- 本数据外键完整无孤儿，结果与内连接一致；右连接的重点是"保留右表全部行"
SELECT p.publisher_name AS 出版社, b.title AS 书名
FROM publishers AS p
RIGHT JOIN books AS b ON p.publisher_id = b.publisher_id
ORDER BY p.publisher_name;

-- ④ 自连接：同一作者的不同作品两两配对
-- b1.book_id < b2.book_id 避免"自己配自己"和"AB/BA"重复
SELECT a.author_name AS 作者, b1.title AS 作品1, b2.title AS 作品2
FROM books AS b1
JOIN books AS b2 ON b1.author_id = b2.author_id AND b1.book_id < b2.book_id
JOIN authors AS a ON b1.author_id = a.author_id
ORDER BY a.author_name;

-- ⑤ 子查询：评分高于全站平均分的书
-- 内层先算 AVG(rating)，外层用它当 WHERE 条件
SELECT title AS 书名, rating AS 评分
FROM books
WHERE rating > (SELECT AVG(rating) FROM books)
ORDER BY rating DESC;

-- ==============================================================================
-- 拓展练习（可选，答案见 day25_homework.md）：
--   用 LEFT JOIN + HAVING 找出"藏书数 >= 3 本"的出版社。
--   把查询⑤的子查询改写成 JOIN 形式（提示：先算平均分作派生表，再 CROSS JOIN）。
-- ==============================================================================
