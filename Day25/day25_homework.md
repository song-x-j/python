# Day25 课后作业：多表关系 / 连接 / 子查询

> 数据：`day25` 库的 `authors` / `publishers` / `books` 三张表（由本计划自建数据导入）。
> 建议先自己在 DataGrip 写，写不出来再看下面的参考答案。

## 一、基础题（必做）

**1. 内连接**：列出评分 ≥ 9.0 的书，显示书名、作者、出版社，按评分降序。

**2. 左连接**：统计每位作者的藏书数（0 本的作者也要列出），按数量降序。

**3. 子查询**：找出与"鲁迅"同出版社的所有书（用子查询先查鲁迅的出版社 ID，不直接写死 ID）。

**4. 自连接**：写出查询"每位作者的作品配对"的 SQL，并说明 `b1.book_id < b2.book_id` 去掉了什么。

## 二、拓展题（选做，对应 SQL 文件末尾的提示）

**5.** 用 `LEFT JOIN + HAVING` 找出藏书数 ≥ 3 本的出版社。

**6.** 把"评分高于平均分"的子查询改写成 JOIN 形式：先算平均分作派生表，再和 books 做 `CROSS JOIN`，在 WHERE 里比较。

## 三、思考题（用的话说清）

7. 内连接和左连接的区别是什么？"统计每个分组的数量（含 0）"为什么必须用左连接？
8. 子查询和 JOIN 什么情况下可以互相改写？为什么"和聚合结果比大小"用子查询更自然？

## 四、LeetCode 加练

9. 在 LeetCode 1「两数之和」基础上，把 `two_sum` 改成：**返回一个字典，key 是补数，value 是其下标**（即把查找过程可视化）。写完后说明字典在这里扮演的角色，和今天 Python 代码里"作者名 → author_id 映射"有什么相通之处。

---

## 参考答案（做完再看）

**1.**
```sql
SELECT b.title, a.author_name, p.publisher_name, b.rating
FROM books AS b
JOIN authors AS a    ON b.author_id = a.author_id
JOIN publishers AS p ON b.publisher_id = p.publisher_id
WHERE b.rating >= 9.0
ORDER BY b.rating DESC;
```

**2.**
```sql
SELECT a.author_name, COUNT(b.book_id) AS 藏书数
FROM authors AS a
LEFT JOIN books AS b ON a.author_id = b.author_id
GROUP BY a.author_name
ORDER BY 藏书数 DESC;
```

**3.**
```sql
SELECT title, publisher_id
FROM books
WHERE publisher_id = (
    SELECT publisher_id FROM authors WHERE author_name = '鲁迅'
);
```
> 注意：books 表存的是 publisher_id，而"鲁迅的出版社"要看他的书的 publisher_id，
> 所以更严谨的写法是 `SELECT publisher_id FROM books WHERE author_id=(SELECT author_id FROM authors WHERE author_name='鲁迅') LIMIT 1`。
> 这正好说明：子查询的粒度要和外层字段对齐。

**4.** 自连接 SQL 见 `day25_books_schema.sql` 查询④；`b1.book_id < b2.book_id` 去掉了
"自己配自己"（同一行）以及"A-B / B-A"这种重复配对，保证每对作品只出现一次。

**5.**
```sql
SELECT p.publisher_name, COUNT(b.book_id) AS 藏书数
FROM publishers AS p
LEFT JOIN books AS b ON p.publisher_id = b.publisher_id
GROUP BY p.publisher_name
HAVING COUNT(b.book_id) >= 3;
```

**6.**
```sql
SELECT b.title, b.rating, t.avg_rating
FROM books AS b
CROSS JOIN (SELECT AVG(rating) AS avg_rating FROM books) AS t
WHERE b.rating > t.avg_rating
ORDER BY b.rating DESC;
```

**7.** 内连接只保留两边都匹配上的行，匹配不上就丢弃；左连接保留左表全部行，右表缺的补 NULL。
统计分组数量（含 0）时必须用左连接，因为内连接会把"没有从表记录"的分组整行丢掉，无法体现 0。

**8.** 只涉及"按条件过滤、不涉及和聚合值比大小"时，子查询常能改写成 JOIN（通常 JOIN 更容易被优化）。
而"某行的值 > 全表平均值"这类需要和聚合结果比较的场景，先用子查询算出聚合值再比较，语义更直接。

**9.**
```python
def build_seen(nums):
    seen = {}
    for i, num in enumerate(nums):
        seen.setdefault(target - num, []).append(i)  # key 是补数，value 是下标列表
    return seen
```
> 相通之处：都是用"键 → 值"的哈希表把一次线性扫描的结果记下来，后续查询 O(1) 命中。
> 今天 Python 脚本用 `author_name -> author_id` 的映射把宽表规范化，本质与此完全一致。
