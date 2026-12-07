-- ============================================
-- Day23 MySQL 学习脚本
-- 今天学：WHERE / ORDER BY / LIMIT / 聚合函数 / GROUP BY
-- ============================================

USE day23;

-- ========== 先准备一批测试数据 ==========
TRUNCATE TABLE student;

INSERT INTO student (name, age, score) VALUES
('张三', 20, 85.5),
('李四', 21, 92.0),
('王五', 19, 58.0),
('赵六', 22, 78.5),
('钱七', 20, 95.0),
('孙八', 21, 66.5),
('周九', 19, 88.0),
('吴十', 22, 45.0);

-- ========== 1. WHERE条件查询 ==========
-- 1.1 等于/大于/小于
SELECT * FROM student WHERE score > 80;
SELECT * FROM student WHERE age = 20;
SELECT * FROM student WHERE score < 60;

-- 1.2 AND / OR 多条件
SELECT * FROM student WHERE age = 20 AND score > 80;
SELECT * FROM student WHERE age = 19 OR score > 90;

-- 1.3 BETWEEN 在某个范围
SELECT * FROM student WHERE score BETWEEN 70 AND 90;

-- 1.4 IN 在几个值里面
SELECT * FROM student WHERE age IN (19, 22);

-- 1.5 LIKE 模糊查询
SELECT * FROM student WHERE name LIKE '张%';

-- ========== 2. ORDER BY 排序 ==========
SELECT * FROM student ORDER BY score DESC;
SELECT * FROM student ORDER BY age ASC, score DESC;

-- ========== 3. LIMIT 取前几条 ==========
SELECT * FROM student ORDER BY score DESC LIMIT 3;

-- ========== 4. 聚合函数 ==========
SELECT COUNT(*) FROM student;
SELECT AVG(score) FROM student;
SELECT MAX(score) FROM student;
SELECT MIN(score) FROM student;
SELECT SUM(score) FROM student;

-- ========== 5. GROUP BY 分组统计 ==========
SELECT age, AVG(score) as avg_score 
FROM student 
GROUP BY age;

SELECT 
  CASE WHEN score >= 60 THEN '及格' ELSE '不及格' END AS level,
  COUNT(*) as cnt
FROM student
GROUP BY level;
