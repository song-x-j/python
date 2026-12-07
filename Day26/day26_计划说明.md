# Day26 计划说明：MySQL 补强③ —— 事务 ACID、索引与 EXPLAIN、视图

## 一、今日目标

前两天（Day24 / Day25）你学会了建规范表、写函数、做多表连接和子查询。但只把查询"写出来"还不够——真正上生产还要解决三件事：

1. **事务（ACID）**：一连串操作要么全部成功、要么全部失败，不能出现"钱扣了、货没发"的半吊子状态。
2. **索引与 EXPLAIN**：数据多了以后查询变慢，怎么让数据库"查得快"，又怎么知道它到底有没有走索引。
3. **视图（VIEW）**：把复杂的统计查询封装成一张"虚拟表"，以后一句话就能复用。

闭环任务：用本计划**自建**的 60 行图书数据（`Day26/day26_data.csv`）建库 → 演示事务的提交/回滚 → 给高频查询字段建索引并用 `EXPLAIN` 对比加索引前后的执行计划 → 用视图封装"高分图书""出版社统计"。数据完全由本计划生成，不读取、不依赖豆包时期的任何旧文件（Day22/books_clean.csv、根目录 douban*.csv 等一律不碰）。

> 说明：60 行数据主要是为了能清楚看到 `EXPLAIN` 的字段含义。真实项目里数据上万行，索引提速会非常明显；这里数据虽小，但执行计划的"该看哪几列"是完全一样的。

## 二、知识点讲解

### 1. 事务 ACID（保证一组操作"要么全成、要么全败"）

**事务（Transaction）** 是一组不可分割的 SQL 操作，要么全部执行成功，要么全部回滚到执行前的状态。最经典的例子是转账：从 A 账户扣 100、给 B 账户加 100，这两步必须捆绑——不能扣了 A 却没加 B。

事务的四个特性，缩写 **ACID**：

| 特性 | 全称 | 含义（大白话） |
|---|---|---|
| **A** 原子性 | Atomicity | 事务是最小的"原子"操作，要么全做，要么全不做；中途出错会回滚（ROLLBACK） |
| **C** 一致性 | Consistency | 事务执行前后，数据的完整性约束不被破坏（如库存不能为负、外键要对得上） |
| **I** 隔离性 | Isolation | 多个事务并发执行时互不干扰，就像各自独占数据库 |
| **D** 持久性 | Durability | 事务一旦提交（COMMIT），改动就永久保存到磁盘，断电也不丢 |

**事务控制语句**：

```sql
START TRANSACTION;   -- 或 BEGIN，开启事务
UPDATE books SET stock = stock - 1 WHERE book_id = 1;  -- 一堆操作
UPDATE books SET stock = stock + 1 WHERE book_id = 2;
COMMIT;              -- 提交：所有改动真正生效
-- 或者
ROLLBACK;            -- 回滚：撤销本次事务所有改动，回到起点
```

几个关键点：

- MySQL 里只有 **InnoDB** 引擎支持事务（MyISAM 不支持），建表要写 `ENGINE=InnoDB`。
- 默认 `autocommit = 1`，即每条 SQL 执行完立刻生效。开启事务后，要 `COMMIT` 才真正落库。
- `ROLLBACK` 靠 undo log（回滚日志）实现；`COMMIT` 的持久性靠 redo log（重做日志）保证。
- 隔离级别从低到高：读未提交 → 读已提交 → 可重复读（MySQL 默认）→ 串行化。级别越高越安全、并发性能越低。

今天用"库存调拨"来演示：把一本书的库存减 n、另一本加 n。正常就 `COMMIT`；模拟中途出错就 `ROLLBACK`，验证原子性。

### 2. 索引（让查询从"翻整本书"变成"查目录"）

**索引（Index）** 是帮助数据库快速定位数据的数据结构。InnoDB 用的是 **B+ 树**索引，你可以把它理解成书的目录：没有目录要一页页翻（全表扫描），有目录就能直接跳到目标页。

常见索引类型：

| 类型 | 语法 | 说明 |
|---|---|---|
| 普通索引 | `INDEX idx_name (col)` | 最常用，纯粹加速查询 |
| 唯一索引 | `UNIQUE INDEX idx (col)` | 索引列值不能重复 |
| 主键索引 | `PRIMARY KEY (col)` | 建表时自动创建，唯一且非空 |
| 组合索引 | `INDEX idx (col1, col2)` | 多列联合，遵循"最左前缀原则" |
| 全文索引 | `FULLTEXT (col)` | 大段文本搜索，本计划不涉及 |

```sql
-- 建表后单独加索引
CREATE INDEX idx_title ON books(title);
-- 或者建表时就写
CREATE TABLE books (
    ...,
    INDEX idx_pub_year (pub_year)
) ENGINE=InnoDB;
-- 查看 / 删除索引
SHOW INDEX FROM books;
DROP INDEX idx_title ON books;
```

**索引不是越多越好**：

- 优点：大幅加快 `WHERE` / `JOIN` / `ORDER BY` 的查询速度。
- 代价：占磁盘空间；每次 `INSERT`/`UPDATE`/`DELETE` 都要维护索引，写变慢。
- 什么时候值得建：出现在 `WHERE` 里的高频字段、区分度高的列（如书名、年份），而"性别"这种只有两三种值的列建索引意义不大。

### 3. EXPLAIN（看数据库到底有没有走索引）

写完了 SQL、也建了索引，怎么知道优化器用没用？用 **`EXPLAIN`**：把它放在 `SELECT` 前面，返回的是"执行计划"而不是查询结果。

```sql
EXPLAIN SELECT * FROM books WHERE title = '算法导论';
```

返回的列里，重点盯这几个：

| 列 | 看什么 |
|---|---|
| **type** | 访问类型，性能从好到差：`system > const > eq_ref > ref > range > index > ALL`。看到 `ALL` 就是全表扫描；`ref`/`range` 通常说明走了索引 |
| **key** | 实际用到的索引名；显示 `NULL` 表示没用任何索引 |
| **possible_keys** | 理论上可能用到的索引 |
| **rows** | 预计要扫描的行数，越小越好 |
| **Extra** | 附加信息，如 `Using where`（做了过滤）、`Using filesort`（额外排序，需警惕）、`Using index`（覆盖索引，很好） |

对比方法：同一条查询，先不建索引跑一次 `EXPLAIN`（type=ALL、key=NULL、rows≈全表行数），建好索引再跑一次（type=ref、key=idx_xxx、rows 骤减）——这就是"索引生效、查询提速"的量化证据。

> 小提醒：优化器有自己的判断，小表上它可能觉得"全表扫描比走索引还快"而故意不用索引，这是正常的。真要强制验证可用 `FORCE INDEX(idx_title)`，但生产环境一般不强制。

### 4. 视图（把复杂查询封装成虚拟表）

**视图（View）** 是一张"虚拟表"：它本身不存数据，只保存一条 `SELECT` 语句。你把它当表来查，数据库会实时执行底层的 SELECT。

```sql
-- 创建视图：只显示评分 >= 9 的高分图书
CREATE VIEW v_high_rating AS
SELECT book_id, title, rating, category
FROM books
WHERE rating >= 9.0;

-- 像普通表一样使用
SELECT * FROM v_high_rating WHERE category = '文学';
```

视图的价值：

- **简化查询**：把多表连接、分组统计这种复杂 SQL 封起来，以后 `SELECT * FROM 视图名` 一句话搞定。
- **统一口径**： everyone 查的是同一份定义，避免各写各的统计逻辑导致结果不一致。
- **安全**：可以只暴露部分字段，隐藏敏感列。

注意：带 `GROUP BY` / `AVG` / `DISTINCT` 的视图通常是**只读**的，不能对它做 UPDATE。今天会建"高分图书"和"出版社统计"两个视图。

## 三、闭环实战任务

1. 运行 `day26_mysql_index_view.py`：读取自建 `day26_data.csv` → 建库 `day26` → 演示事务提交/回滚 → 建索引并对同一查询做 `EXPLAIN` 前后对比 → 建视图并查询。
2. 打开 `day26_index_view.sql` 在 DataGrip 里跑一遍：看懂 `START TRANSACTION`/`COMMIT`/`ROLLBACK`、`CREATE INDEX`、`EXPLAIN`、`CREATE VIEW`。
3. 验收：索引前后 `EXPLAIN` 的 `type`/`key`/`rows` 有可见变化；事务回滚后库存恢复原值；两个视图能查出正确统计。

> 没装 MySQL 也能学：`.py` 脚本会先用纯标准库做一个"本地索引原理演示"——用字典（哈希索引）对比全表扫描的查找次数，帮你直观理解"索引为什么快"，再尝试连接数据库跑完整闭环（缺库时给友好提示，不崩溃）。

## 四、DataGrip 怎么用（沿用前几天）

1. DataGrip → 数据源 MySQL → `localhost:3306` / `root` / `root123456`。
2. Python 脚本运行后能看到 `day26` 库和 `books` 表。
3. 双击 `day26_index_view.sql`，右上角选 `day26` 库执行；重点看 `EXPLAIN` 那两段输出和 `SELECT * FROM v_xxx`。
4. 想观察事务：先单独执行"回滚演示"那段，再去 `books` 表看库存有没有变化（应该没变）。

## 五、验收标准

- [ ] 能说清 ACID 四个字母分别代表什么，以及 `COMMIT` / `ROLLBACK` 的区别。
- [ ] 索引前后各跑一次 `EXPLAIN`，能指出 `type` 从 `ALL` 变成 `ref` / `key` 不再是 `NULL` / `rows` 变小。
- [ ] 理解索引"加速查询但拖慢写入"的取舍，知道哪些字段值得建索引。
- [ ] 两个视图（`v_high_rating`、`v_publisher_stats`）能查出正确结果，并说清视图"不存数据只存定义"。

## 六、每日 LeetCode

**LeetCode 704 · 二分查找（简单）**

> 给定一个 **n 个元素的有序（升序）整型数组** `nums` 和一个目标值 `target`，写一个函数搜索 `nums` 中的 `target`，如果存在返回下标，否则返回 `-1`。
>
> 例 1：`nums = [-1, 0, 3, 5, 9, 12], target = 9` → 返回 `4`
> 例 2：`nums = [-1, 0, 3, 5, 9, 12], target = 2` → 返回 `-1`
>
> 要求：时间复杂度 O(log n)。

**为什么今天做这道题**：今天学索引，索引的本质就是"把数据按某种顺序组织好，查询时快速定位"。数据库 B+ 树索引内部定位用的正是二分思想。这道题就是"有序数据快速查找"的最小模型——把它搞懂，你就理解了索引为什么能把 O(n) 的全表扫描降到 O(log n)。

**思路（二分）**：

1. 用 `left`、`right` 两个指针框住搜索范围，初始覆盖整个数组。
2. 只要 `left <= right`，就取中点 `mid`。
3. 如果 `nums[mid]` 正好等于 `target`，返回 `mid`。
4. 如果 `nums[mid] < target`，说明目标在右半边，令 `left = mid + 1`。
5. 如果 `nums[mid] > target`，说明目标在左半边，令 `right = mid - 1`。
6. 循环结束还没找到，返回 `-1`。

每次把范围砍一半，所以 n 个元素最多查 log₂n 次。

```python
def search(nums, target):
    left, right = 0, len(nums) - 1          # 搜索范围：闭区间 [left, right]
    while left <= right:                    # 范围还没空就继续
        mid = left + (right - left) // 2     # 中点，防溢出的通用写法（Python 里 // 即可）
        if nums[mid] == target:             # 命中
            return mid
        elif nums[mid] < target:            # 目标在右半边
            left = mid + 1
        else:                               # 目标在左半边
            right = mid - 1
    return -1                               # 没找到


print(search([-1, 0, 3, 5, 9, 12], 9))      # 4
print(search([-1, 0, 3, 5, 9, 12], 2))      # -1
```

**和索引的呼应**：全表扫描像"从第 1 行逐行找到第 60 行"（最坏 60 次）；走了索引的有序查找像二分（60 行约 6 次）。数据量大到 100 万行时，这个差距就是"几分钟"和"几毫秒"的区别。

## 七、今日文件（生成时若同名已存在则跳过并在本文件注明）

- `day26_计划说明.md`（本文件）
- `day26_data.csv`：本计划自建数据源（60 行图书数据，用于建索引 / 视图 / 事务演示）
- `day26_mysql_index_view.py`：读 CSV → 本地索引原理演示 → 事务 → 索引 → EXPLAIN 对比 → 视图（开头大段知识点讲解，逐行中文注释）
- `day26_index_view.sql`：建库建表插数据 + 事务 + 索引 + EXPLAIN + 视图完整脚本（带注释讲解）
- `day26_练习.md`：配套随堂习题（含参考答案）
- `day26_homework.md`：课后综合作业

> 跳过说明：本次为首次生成，Day26 目录原为空，以上文件均为新建，无同名文件被跳过。
