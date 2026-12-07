# Day25 配套练习：多表关系 / 连接 / 子查询

> 针对今天**每个知识点**的随堂练习，题型含选择 / 填空 / 判断 / 简答 / 实操。
> 与 `day25_homework.md`（课后综合作业）分工不同：这里重基础概念与单项技能，作业重综合闭环。
> 数据表：`authors` / `publishers` / `books`（自建数据，12 本书）。
> 建议先自己做，再看文末参考答案。

---

## 一、选择题（单选）

**1.** 一个作者可以写多本书，一本书只属于一个作者。在规范建表时，外键应该放在哪张表？
- A. authors（作者表）
- B. publishers（出版社表）
- C. books（图书表）
- D. 三张表都放

**2.** 要统计"每个出版社的藏书数，包括一本都没有的出版社"，应该用哪种连接？
- A. INNER JOIN
- B. LEFT JOIN（publishers 作左表）
- C. RIGHT JOIN（publishers 作左表）
- D. CROSS JOIN

**3.** 关于自连接，下列说法正确的是？
- A. 自连接只能用于有两张结构不同的表
- B. 自连接必须给同一张表起两个不同别名
- C. 自连接不能用 `ON` 指定条件
- D. MySQL 不支持自连接

**4.** `SELECT * FROM books WHERE rating > (SELECT AVG(rating) FROM books);` 中，子查询出现在哪个位置？
- A. SELECT 后作字段
- B. FROM 后作临时表
- C. WHERE 后作条件
- D. GROUP BY 后作分组

---

## 二、填空题

**5.** 补全内连接，查出每本书的书名和作者名（用 `ON` 写出连接条件）：
```sql
SELECT b.title, a.author_name
FROM books AS b
INNER JOIN authors AS a ON ____________________;
```

**6.** 外键的作用是保证子表中的外键值必须能在父表的 ______ 中找到，避免出现"孤儿记录"。

**7.** 左连接 `A LEFT JOIN B` 以 ______ 表为准，该表的行全部保留；B 表匹配不到时对应字段填 ______。

**8.** 子查询和连接常常可以互相改写，但"某行的值与全表聚合结果比较大小"这类场景，用 ______ 写语义更直接。

---

## 三、判断题（对 / 错，并说明原因）

**9.** 内连接会保留左表的所有行，即使右表没有匹配。（  ）

**10.** `COUNT(b.book_id)` 在左连接中统计空组时会得到 0，而 `COUNT(*)` 会得到 1。（  ）

**11.** 自连接时如果不起别名，MySQL 会因为无法区分两张"同名"的表而报错。（  ）

---

## 四、简答题

**12.** 用一句话说清外键 `FOREIGN KEY (author_id) REFERENCES authors(author_id)` 的意义。

**13.** 什么情况下"子查询能改写成 JOIN，优先用 JOIN"？什么情况下用子查询更自然？各举一个今天的例子。

---

## 五、实操题（在 DataGrip 里跑）

**14.** 写 SQL：查出每位作者及其藏书数，只显示藏书数 ≥ 2 的作者，按数量降序。（提示：分组 + 聚合 + HAVING）

**15.** 写 SQL：找出与"《活着》"同一出版社的所有书（书名 + 出版社），用**子查询**实现，不能直接写死出版社 ID。

**16.** 把下面这条子查询改写成 JOIN（派生表 + CROSS JOIN）形式：
```sql
SELECT title, rating FROM books
WHERE rating > (SELECT AVG(rating) FROM books);
```

---

## 参考答案

**1.** C　解析：一对多关系，外键放在"多"的一方（books），指向"一"的一方主键。

**2.** B　解析：左连接以左表为准，publishers 作左表时，即使某出版社没书也会保留，计数为 0。

**3.** B　解析：自连接是表和自己连，必须用两个别名区分，如 b1、b2。MySQL 完全支持。

**4.** C　解析：子查询嵌在 `WHERE` 之后作过滤条件。

**5.** `b.author_id = a.author_id`

**6.** 主键（PRIMARY KEY）

**7.** 左（A 表）；NULL（空值）

**8.** 子查询

**9.** 错。那是左连接的行为；内连接只保留两边都匹配上的行，匹配不上就丢弃。

**10.** 对。左连接空组的右表字段是 NULL，`COUNT(字段)` 不计 NULL 得 0，`COUNT(*)` 计整行得 1。

**11.** 对。同一张表出现两次，MySQL 无法区分，必须用别名（如 b1、b2）。

**12.** 它保证 books.author_id 的取值必须是 authors 表里已经存在的主键值，否则插入/更新会被拒绝，从而杜绝"指向不存在作者"的脏数据。

**13.** 单纯"按条件过滤、能从父表连到子表取字段"的场景，子查询和 JOIN 都能写，优先 JOIN（优化器更好发力，如"查每本书的作者名"）。
而"某行的值与全表聚合结果比较"（如评分 > 全站平均分）或"先查出一个 ID 再当条件"（如查某作者的书）这类，用子查询语义更直接、更易读。

**14.**
```sql
SELECT a.author_name, COUNT(b.book_id) AS 藏书数
FROM authors AS a
LEFT JOIN books AS b ON a.author_id = b.author_id
GROUP BY a.author_name
HAVING COUNT(b.book_id) >= 2
ORDER BY 藏书数 DESC;
```

**15.**
```sql
SELECT title, publisher_name
FROM books
JOIN publishers USING (publisher_id)
WHERE publisher_id = (
    SELECT publisher_id FROM books WHERE title = '活着'
);
```
> 更严谨：若要先由书名定位作者再由作者定位出版社，可再嵌一层子查询。本例《活着》直接存了 publisher_id，一层即可。

**16.**
```sql
SELECT b.title, b.rating, t.avg_rating
FROM books AS b
CROSS JOIN (SELECT AVG(rating) AS avg_rating FROM books) AS t
WHERE b.rating > t.avg_rating
ORDER BY b.rating DESC;
```
