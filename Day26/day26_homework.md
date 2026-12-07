# Day26 课后作业：事务 / 索引 / EXPLAIN / 视图

> 数据：`day26` 库的 `books` 表（由本计划自建的 60 行数据导入）。
> 建议先自己在 DataGrip / Python 里写，写不出来再看下方参考答案。
> 与 `day26_练习.md`（单项随堂练习）分工不同：这里侧重**综合闭环**与**把知识迁移到新场景**。

## 一、基础题（必做）

**1. 事务一致性**：写一个事务，完成"图书入库盘点"——给 `book_id` 为偶数的书库存各加 10。要求：
   - 用 `START TRANSACTION` 开启；
   - 提交后查询验证偶数 id 的书库存确实增加了；
   - 再写一遍同样的逻辑但用 `ROLLBACK` 结尾，说明查询结果会怎样。

**2. EXPLAIN 综合分析**：对下面三条查询分别跑 `EXPLAIN`（当前已有 `idx_title` / `idx_pub_year` / `idx_category`）：
   ```sql
   SELECT * FROM books WHERE title = '史记';
   SELECT * FROM books WHERE pub_year > 2016;
   SELECT * FROM books WHERE category = '历史' AND pub_year = 2015;
   ```
   每条记录下 `type` / `key` / `rows` 三列的值，并说明该查询用上了哪个索引、为什么。

**3. 视图封装**：创建视图 `v_category_stats`，统计每个类别（category）的：藏书数、平均评分、平均价格、最高评分。要求字段起中文别名，并按藏书数降序。创建后用 `SELECT * FROM v_category_stats;` 查看结果。

## 二、拓展题（选做，对应 SQL 文件末尾提示）

**4. 组合索引与最左前缀**：
   - 建一个组合索引 `CREATE INDEX idx_title_year ON books(title, pub_year);`
   - 跑 `EXPLAIN SELECT * FROM books WHERE title = '史记' AND pub_year = 2013;`（预期能用上组合索引）
   - 再跑 `EXPLAIN SELECT * FROM books WHERE pub_year = 2013;`（只给第二列条件）
   - 用自己的话解释：为什么第二个查询用不上这个组合索引？这就是"最左前缀原则"。

**5. 索引取舍论述**：现在要给 `rating`（评分）字段决定是否建索引。请结合今天学的"索引代价"，分析：什么情况下值得给 rating 建索引，什么情况下不值得？并写出建索引与删索引的 SQL。

## 三、Python 综合（把闭环串起来）

**6.** 在 `day26_mysql_index_view.py` 的基础上思考并回答（可写几行伪代码或说明）：
   - 今天的脚本里，`local_index_demo()` 用字典模拟索引。如果不用数据库，你能用 Python 标准库模拟一次"EXPLAIN 对比"吗？提示：对同一个查找任务，分别用"遍历列表"和"查字典"两种方式，统计各自的比较次数并打印。
   - 事务的"原子性"在 Python + pymysql 里是靠 `conn.commit()` / `conn.rollback()` 实现的。如果 `UPDATE` 语句执行到一半抛了异常但你**忘了写 rollback**，直接关闭连接，会发生什么？（提示：思考未提交事务在连接断开时的默认行为）

## 四、LeetCode 加练

**7.** 在 LeetCode 704「二分查找」基础上，把 `search` 改成：**若 target 不存在，返回它应该被插入的位置**（保持数组有序）。
   - 例：`nums = [1, 3, 5, 6], target = 2` → 返回 `1`；`target = 7` → 返回 `4`；`target = 0` → 返回 `0`。
   - （这就是 LeetCode 35「搜索插入位置」）写完后说明：二分查找的 `left` 指针最终为什么恰好停在插入位置？

---

## 参考答案（做完再看）

**1.**
```sql
-- 提交版
START TRANSACTION;
UPDATE books SET stock = stock + 10 WHERE book_id % 2 = 0;
COMMIT;
SELECT book_id, stock FROM books WHERE book_id % 2 = 0;  -- 库存已 +10

-- 回滚版
START TRANSACTION;
UPDATE books SET stock = stock + 10 WHERE book_id % 2 = 0;
ROLLBACK;
SELECT book_id, stock FROM books WHERE book_id % 2 = 0;  -- 库存与最初一致，未变化
```
> 关键：`% 2 = 0` 取偶数 id；COMMIT 让改动生效，ROLLBACK 撤销改动，查询结果回到事务前的值。

**2.**
```sql
-- ① 用 idx_title（等值查找）
EXPLAIN SELECT * FROM books WHERE title = '史记';
-- 预期：type=ref, key=idx_title, rows≈1

-- ② 用 idx_pub_year（范围查找）
EXPLAIN SELECT * FROM books WHERE pub_year > 2016;
-- 预期：type=range, key=idx_pub_year, rows=匹配的行数

-- ③ 两个索引都可能用，优化器择其一（或做索引合并）
EXPLAIN SELECT * FROM books WHERE category = '历史' AND pub_year = 2015;
-- 预期：key 显示 idx_category 或 idx_pub_year 之一；优化器选它认为代价更小的
```
> 说明：① 等值命中 title 索引；② 范围条件命中 pub_year 索引，type 为 range；③ 两个条件各有索引，优化器会估算选择——这正是"EXPLAIN 能看出优化器决策"的价值。小表上也可能出现全表扫描，属正常。

**3.**
```sql
CREATE OR REPLACE VIEW v_category_stats AS
SELECT category AS 类别,
       COUNT(*) AS 藏书数,
       ROUND(AVG(rating), 2) AS 平均评分,
       ROUND(AVG(price), 2) AS 平均价格,
       MAX(rating) AS 最高评分
FROM books
GROUP BY category
ORDER BY 藏书数 DESC;

SELECT * FROM v_category_stats;
```

**4.**
```sql
CREATE INDEX idx_title_year ON books(title, pub_year);

EXPLAIN SELECT * FROM books WHERE title = '史记' AND pub_year = 2013;
-- 能用上 idx_title_year（两个条件都用到了）

EXPLAIN SELECT * FROM books WHERE pub_year = 2013;
-- 用不上（或用得很有限），因为缺了最左列 title
```
> 最左前缀原则：组合索引 `(title, pub_year)` 相当于先按 title 排序、再在相同 title 内按 pub_year 排序。只有从最左列 `title` 开始给条件，才能利用这个有序结构；跳过 title 只用 pub_year，索引里 pub_year 并不是全局有序的，所以无法高效定位。

**5.** 值得建的情况：`rating` 经常出现在 WHERE 里做范围筛选（如 `WHERE rating >= 9.0`），且数据量较大、评分值区分度较好时，建索引能明显加速。
不值得的情况：如果很少按 rating 查、或 rating 取值高度集中（大部分都是 8~9 分）、或表写入非常频繁（建索引会拖慢每次写），则得不偿失。
```sql
CREATE INDEX idx_rating ON books(rating);   -- 建
DROP INDEX idx_rating ON books;             -- 删
```

**6.**
- 第一问：可以。思路是对同一批数据（60 行），"全表扫描"用 `for` 循环逐个比较并累计次数（最坏 60 次），"索引查找"先建 `{书名: 记录}` 字典（建一次 O(n)），再 `dict.get()` 一次命中。分别打印比较次数，就能像 EXPLAIN 的 `rows` 一样量化对比。这正是 `local_index_demo()` 做的事情。
- 第二问：如果 `UPDATE` 抛异常却忘了 `rollback`，事务会一直处于"未提交"状态。当连接被关闭（close）时，MySQL 会自动回滚该连接上未提交的事务。所以数据通常不会错误落地——但这是被动兜底，**规范做法是主动 `try/except` + 在 except 里显式 `conn.rollback()`**，不要依赖连接断开的隐式行为，否则连接可能长时间占用锁、阻塞其他操作。

**7.**
```python
def search_insert(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid                 # 找到，直接返回下标
        elif nums[mid] < target:
            left = mid + 1             # 目标在右半边
        else:
            right = mid - 1            # 目标在左半边
    return left                        # 没找到：left 就是应插入的位置

print(search_insert([1, 3, 5, 6], 2))  # 1
print(search_insert([1, 3, 5, 6], 7))  # 4
print(search_insert([1, 3, 5, 6], 0))  # 0
```
> 为什么 `left` 恰好是插入位置：循环结束时 `left > right`，且 `left` 左侧所有元素都 `< target`、`left` 及其右侧所有元素都 `>= target`（因为每次 `nums[mid] < target` 才右移 left，`nums[mid] > target` 才左移 right）。这个"左小右大"的分界点，正是把 target 插入后仍能保持有序的位置。
