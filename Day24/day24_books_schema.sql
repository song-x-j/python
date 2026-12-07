-- ============================================================
-- Day24 SQL案例：建规范表 + 约束 + 内置函数查询
-- 用法：在 DataGrip 里打开本文件，先连到 MySQL，选中 day24 库执行
-- 也可在命令行：mysql -u root -p < day24_books_schema.sql
-- ============================================================

-- ---------- 第1步：建库 ----------
-- IF NOT EXISTS：如果库已存在就不重复建，避免报错
CREATE DATABASE IF NOT EXISTS day24 DEFAULT CHARACTER SET utf8mb4;
USE day24;

-- ---------- 第2步：建出版社表（父表） ----------
-- 设计思路：出版社信息独立成表，图书表只存出版社编号，避免反复写长名字
DROP TABLE IF EXISTS publisher;
CREATE TABLE publisher (
    id   INT AUTO_INCREMENT,          -- 自增主键，不用手动填
    name VARCHAR(100) NOT NULL,       -- 非空约束：出版社名必须有
    PRIMARY KEY (id),                 -- 主键约束：唯一标识每行
    UNIQUE KEY uk_name (name)         -- 唯一约束：出版社名不能重复
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------- 第3步：建图书表（子表） ----------
DROP TABLE IF EXISTS books;
CREATE TABLE books (
    id           INT AUTO_INCREMENT,
    title        VARCHAR(200) NOT NULL,   -- 非空：书名不能为空
    author       VARCHAR(100),
    rating       DECIMAL(3,1),            -- 评分，如 9.7
    raters       INT,                     -- 评价人数
    price        DECIMAL(10,2),           -- 价格
    pub_year     INT,                     -- 出版年份
    pub_date     DATE,                    -- 出版日期，日期类型方便用日期函数
    publisher_id INT,                     -- 外键：指向出版社表
    created_at   DATETIME DEFAULT NOW(),  -- 入库时间，默认当前时间（日期函数）
    PRIMARY KEY (id),
    -- 外键约束：publisher_id 必须是 publisher.id 里存在的值
    CONSTRAINT fk_publisher FOREIGN KEY (publisher_id) REFERENCES publisher(id),
    -- 检查约束：评分必须在 0~10 之间（MySQL 8.0.16+ 才真正生效）
    CONSTRAINT ck_rating CHECK (rating >= 0 AND rating <= 10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 第4步：函数查询示例（today的核心）
-- 说明：下面的查询要在数据导入之后运行才有结果
--       （先运行 day24_mysql_func.py 导入数据）
-- ============================================================

-- 【字符串函数】CONCAT 拼接：把书名包上书名号，和作者拼成一句
SELECT CONCAT('《', title, '》  作者：', author) AS book_info
FROM books
LIMIT 5;

-- 【字符串函数】LEFT 取前几个字 / CHAR_LENGTH 算字数
SELECT title, LEFT(title, 4) AS title_short, CHAR_LENGTH(title) AS len
FROM books
LIMIT 5;

-- 【数值函数】ROUND + AVG：保留两位小数的平均分
SELECT ROUND(AVG(rating), 2) AS avg_rating,
       MAX(rating)           AS max_rating,
       MIN(rating)           AS min_rating,
       COUNT(*)              AS book_count
FROM books;

-- 【数值函数】把评分按区间分档（CASE 表达式配合聚合）
SELECT CASE
           WHEN rating >= 9.0 THEN '9分以上'
           WHEN rating >= 8.0 THEN '8-9分'
           ELSE '8分以下'
       END AS score_level,
       COUNT(*) AS cnt
FROM books
GROUP BY score_level;

-- 【日期函数】YEAR 取年份分组统计
SELECT YEAR(pub_date) AS year, COUNT(*) AS cnt, ROUND(AVG(rating), 2) AS avg_score
FROM books
WHERE pub_date IS NOT NULL
GROUP BY YEAR(pub_date)
ORDER BY year DESC
LIMIT 10;

-- 【日期函数】DATE_FORMAT 按中文格式输出
SELECT title, DATE_FORMAT(pub_date, '%Y年%m月') AS pub_cn
FROM books
WHERE pub_date IS NOT NULL
LIMIT 5;

-- 【字符串+数值】REPLACE 处理人数（如果人数里混了"人评价"字样）
-- SELECT REPLACE(raters, '人评价', '') FROM books;  -- raters 已是纯数字时不需要

-- 【综合】多表 JOIN：查每本书的出版社名字（外键的实际用途）
SELECT b.title, p.name AS publisher, b.rating
FROM books b
JOIN publisher p ON b.publisher_id = p.id
ORDER BY b.rating DESC
LIMIT 10;

-- ---------- 验证约束是否生效（可选，故意插错数据看报错） ----------
-- 下面这句会失败，因为评分 99 违反 CHECK 约束（8.0.16+）
-- INSERT INTO books (title, rating) VALUES ('测试', 99);

-- 下面这句会失败，因为出版社名重复违反 UNIQUE 约束
-- INSERT INTO publisher (name) VALUES ('人民文学出版社');
