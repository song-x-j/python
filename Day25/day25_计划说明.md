# Day25 计划说明：MySQL 补强② —— 多表关系、连接与子查询

## 一、今日目标

昨天（Day24）你学会了用**约束**建规范表、用**函数**处理字段。但现实里数据几乎不会只待在一张表里：一本书有作者、有出版社，一个岗位有技能、有城市。今天补上关系型数据库最核心的一块：

1. **多表关系**：一对多 / 多对一 / 多对多，以及用外键把表"连"起来。
2. **四种连接**：内连接 `INNER JOIN`、左连接 `LEFT JOIN`、右连接 `RIGHT JOIN`、自连接（表自己和自己连）。
3. **子查询**：把一条查询的结果当另一条查询的条件或临时表。

闭环任务：把本计划**自建**的图书宽表数据（`Day25/day25_data.csv`，12 本中外名著）规范化拆成**作者表 + 出版社表 + 图书表**三张表，导入 MySQL，再写 5 个多表查询跑通。数据完全由本计划生成，不读取、不依赖豆包时期的任何旧文件（Day22/books_clean.csv、根目录 douban*.csv 等一律不碰）。

## 二、知识点讲解

### 1. 多表关系与外键（为什么要拆表）

如果一张表既存书名、又存作者国籍、又存出版社城市，同一个作者写三本书就要把国籍重复存三遍——这叫**数据冗余**，改一个人的国籍要改三处，容易漏。

拆分思路：

- **作者表 `authors`**：一个作者一行（`author_id` 主键）。
- **出版社表 `publishers`**：一个出版社一行（`publisher_id` 主键）。
- **图书表 `books`**：一本书一行，只存 `author_id`、`publisher_id` 两个外键指向上面两张表。

关系类型：

| 关系 | 例子 | 存法 |
|---|---|---|
| 一对多 | 一个作者 → 多本书 | 在"多"的一方（books）放外键 `author_id` |
| 多对一 | 多本书 → 一个出版社 | 同样在 books 放外键 `publisher_id` |
| 多对多 | 一本书 → 多个作者 | 需要中间表（本次数据每本书单一作者，暂不涉及） |

外键 `FOREIGN KEY (author_id) REFERENCES authors(author_id)` 的作用是：保证 books 里不会出现一个根本不存在的作者 ID。

### 2. 内连接 INNER JOIN（只取"能对上"的行）

```sql
SELECT b.title, a.author_name, p.publisher_name
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.author_id
INNER JOIN publishers AS p ON b.publisher_id = p.publisher_id;
```

`ON` 后面是连接条件。内连接只返回三张表都能匹配上的行——只要某本书的外键在另一张表找不到，这行就被丢掉。

### 3. 左连接 LEFT JOIN（保留左表全部行）

```sql
SELECT p.publisher_name, COUNT(b.book_id) AS book_count
FROM publishers AS p
LEFT JOIN books AS b ON p.publisher_id = b.publisher_id
GROUP BY p.publisher_name;
```

左连接以**左表**（publishers）为准：即使某个出版社一本书都没有，它也会出现，`COUNT(b.book_id)` 为 0。这在做"统计每个分组的数量（含空组）"时非常关键。右连接 `RIGHT JOIN` 正好相反，以右表为准，实际中用得少（把表顺序换一下就能用左连接替代）。

### 4. 自连接（表自己和自己连）

同一个表和自己做连接，用来查"同表内的关系"。本次用它做**同作者作品配对**：让 books 表以两个别名 `b1`、`b2` 各出场一次，找作者相同但书不同的两两组合。

```sql
SELECT b1.title AS book1, b2.title AS book2, a.author_name
FROM books AS b1
JOIN books AS b2 ON b1.author_id = b2.author_id AND b1.book_id < b2.book_id
JOIN authors AS a ON b1.author_id = a.author_id;
```

`b1.book_id < b2.book_id` 是为了避免"自己配自己"和"AB / BA"重复配对。

### 5. 子查询（查询套查询）

子查询就是把一条 SELECT 的结果塞进另一条里，三种常见位置：

- **作条件**（WHERE）：找出评分高于全站平均分的书。
  ```sql
  SELECT title, rating FROM books
  WHERE rating > (SELECT AVG(rating) FROM books);
  ```
- **作临时表**（FROM）：先分组算出每出版社平均分，再排序。
- **作字段**（SELECT）：给每本书附上全站平均分（标量子查询）。

子查询和连接常常能互相改写：能用 `JOIN` 写清楚的，一般优先 `JOIN`（优化器更好发力）；但"和聚合结果比大小"这类，子查询更自然。

## 三、闭环实战任务

1. 运行 `day25_mysql_joins.py`：读取自建 `day25_data.csv` → 规范化拆三张表 → 自动建库 `day25`、建表、导入 → 依次执行 5 个多表查询并打印结果。
2. 打开 `day25_books_schema.sql` 在 DataGrip 里跑一遍：看懂每条 `JOIN` / `LEFT JOIN` / 自连接 / 子查询，并对照 Python 打印的结果。
3. 验收 5 个查询：内连接完整信息、左连接出版社藏书统计、右连接示例、自连接同作者配对、子查询高于均分。

## 四、DataGrip 怎么用（沿用昨天）

1. DataGrip → 数据源 MySQL → `localhost:3306` / `root` / `root123456`。
2. 连上后能看到 `day25` 库和 `authors` / `publishers` / `books` 三张表。
3. 双击 `day25_books_schema.sql`，右上角选 `day25` 库，执行（Run）即可看到每个查询的结果。
4. Python 负责自动化建表导入，SQL 在 DataGrip 里验证——两边连同一个库，数据互通。

## 五、验收标准

- [ ] `day25` 库建好，有 `authors`、`publishers`、`books` 三张表，主键 / 外键 / 唯一约束齐全。
- [ ] 12 本书成功导入，外键全部对得上（无孤儿记录）。
- [ ] 5 个多表查询全部跑通，结果与预期一致（左连接里空出版社计数为 0）。
- [ ] 能自己说清：内连接和左连接的区别、自连接为什么要起别名、子查询能用 JOIN 改写。

## 六、每日 LeetCode

**LeetCode 1 · 两数之和（简单）**

> 给定一个整数数组 `nums` 和一个目标值 `target`，请找出数组中和为 `target` 的两个整数的**下标**。假设每种输入只对应一个答案，且同一个元素不能用两次。
>
> 例：`nums = [2, 7, 11, 15], target = 9` → 返回 `[0, 1]`（因为 nums[0]+nums[1]=2+7=9）。

**为什么今天做这道题**：今天 Python 代码里要把"作者姓名"映射成"作者 ID"，用的正是哈希表（dict）。两数之和就是哈希表最经典的入门题——和今天的"映射 / 查找"思想完全呼应。

**思路（一次遍历，O(n)）**：

1. 准备一个空字典 `seen`，键是数值，值是它的下标。
2. 遍历数组，对每个 `num`，算补数 `need = target - num`。
3. 如果 `need` 已经在 `seen` 里，说明找到了，返回 `[seen[need], 当前下标]`。
4. 否则把 `{num: 当前下标}` 存入 `seen`，继续下一个。

这样每个元素只查一次、存一次，一遍扫描搞定，比双重循环的 O(n²) 快得多。

```python
def two_sum(nums, target):
    seen = {}                       # 哈希表：数值 -> 下标
    for i, num in enumerate(nums):
        need = target - num         # 需要的补数
        if need in seen:            # 补数之前出现过，配对成功
            return [seen[need], i]
        seen[num] = i               # 没找到就记下当前数值和下标
    return []                       # 题目保证有解，这里兜底


print(two_sum([2, 7, 11, 15], 9))   # [0, 1]
print(two_sum([3, 2, 4], 6))        # [1, 2]
```

## 七、今日文件（生成时若同名已存在则跳过并在本文件注明）

- `day25_计划说明.md`（本文件）
- `day25_data.csv`：本计划自建数据源（12 本图书宽表，含作者 / 出版社冗余字段，供规范化拆分）
- `day25_mysql_joins.py`：读 CSV → 拆三表 → 建库导入 → 5 个多表查询（开头大段知识点讲解，逐行中文注释）
- `day25_books_schema.sql`：建表 + 5 个多表查询示例（带注释讲解）
- `day25_homework.md`：课后作业

> 跳过说明：本次为首次生成，以上文件均为新建，无同名文件被跳过。
