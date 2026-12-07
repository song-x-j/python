# Day26 配套练习：事务 ACID / 索引 / EXPLAIN / 视图

> 针对今天**每个知识点**的随堂练习，题型含选择 / 填空 / 判断 / 简答 / 实操。
> 与 `day26_homework.md`（课后综合作业）分工不同：这里重基础概念与单项技能，作业重综合闭环与迁移。
> 数据表：`day26` 库的 `books`（自建数据，60 行图书）。
> 建议先自己做，再看文末参考答案。

---

## 一、选择题（单选）

**1.** 事务的四个特性 ACID 中，"原子性"对应的是哪个字母？
- A. A
- B. C
- C. I
- D. D

**2.** 执行 `ROLLBACK` 后，事务中所做的修改会怎样？
- A. 全部生效
- B. 全部撤销，回到事务开始前的状态
- C. 只撤销最后一条
- D. 报错中断

**3.** MySQL 中支持事务的存储引擎是？
- A. MyISAM
- B. InnoDB
- C. MEMORY
- D. CSV

**4.** 用 `EXPLAIN` 查看执行计划时，`type` 列出现哪个值代表"全表扫描"（性能最差）？
- A. const
- B. ref
- C. range
- D. ALL

**5.** `EXPLAIN` 结果里 `key` 列显示为 `NULL`，说明什么？
- A. 查询用了主键
- B. 没有使用任何索引
- C. 索引名恰好叫 NULL
- D. 查询报错了

**6.** 关于视图（VIEW），下列说法正确的是？
- A. 视图会实际存储一份数据副本
- B. 视图本身只保存 SELECT 定义，不存数据
- C. 视图不能像表一样被 SELECT
- D. 所有视图都可以自由 UPDATE

---

## 二、填空题

**7.** 开启事务的语句是 `______` 或 `BEGIN`；提交事务用 `______`；撤销事务用 `ROLLBACK`。

**8.** ACID 四个字母分别代表：A 原子性、C ______、I ______、D 持久性。

**9.** InnoDB 的索引底层数据结构是 ______ 树。

**10.** 给 `books` 表的 `title` 列建普通索引的 SQL 是：`CREATE ______ idx_title ON books(title);`。

**11.** 带 `GROUP BY` / `AVG` 这类聚合的视图通常是 ______（只读 / 可写）的。

---

## 三、判断题（对 / 错，并说明原因）

**12.** MySQL 默认 `autocommit = 1`，即每条 SQL 执行完立即生效，不显式开启事务就没有回滚机会。（  ）

**13.** 索引建得越多越好，因为它只提升查询速度、没有任何副作用。（  ）

**14.** 在同一个查询上，建索引前后各跑一次 `EXPLAIN`，如果 `type` 从 `ALL` 变成 `ref`、`rows` 变小，就说明索引生效了。（  ）

---

## 四、简答题

**15.** 用转账的例子说清"为什么需要事务的原子性"：如果从 A 扣钱和给 B 加钱这两步之间程序崩溃了，没有事务会发生什么？

**16.** 索引能加速查询，但也提到"不要滥用"。请说出索引的两个代价，并举一个"不适合建索引"的字段例子。

**17.** 视图"不存数据只存定义"，那查询视图时数据从哪来？视图的主要价值有哪些（至少说两点）？

---

## 五、实操题（在 DataGrip 里跑，数据表为 day26.books）

**18.** 写一段完整的事务 SQL：把 `book_id = 3` 的库存减 3、`book_id = 4` 的库存加 3，然后**提交**。要求写出 `START TRANSACTION`、`UPDATE`、`COMMIT`。

**19.** 写一段事务 SQL，要求执行后库存**不发生任何变化**：先修改 `book_id = 5` 的库存，再用 `ROLLBACK` 撤销，并写一句 SELECT 验证库存没变。

**20.** 给 `books` 表的 `price` 列建一个普通索引 `idx_price`，然后用 `SHOW INDEX FROM books;` 确认它已存在。

**21.** 对这条查询先跑 `EXPLAIN`：`SELECT * FROM books WHERE pub_year = 2017;`。当前表上 `idx_pub_year` 已存在，请说出你预期 `type` 和 `key` 列大概会显示什么，并解释为什么。

**22.** 创建一个视图 `v_tech_books`，只显示类别为"科技"的书（字段：book_id、title、rating），然后用一条 SQL 查询这个视图里评分最高的 3 本。

---

## 参考答案

**1.** A　解析：A=Atomicity 原子性，C=Consistency 一致性，I=Isolation 隔离性，D=Durability 持久性。

**2.** B　解析：ROLLBACK 撤销事务内所有未提交的修改，把数据恢复到事务开始前的状态，这正是原子性的体现。

**3.** B　解析：只有 InnoDB 支持事务；MyISAM 不支持事务，这也是现在默认用 InnoDB 的原因之一。

**4.** D　解析：`ALL` 表示全表扫描，性能最差；`const`/`ref`/`range` 都不同程度用到了索引。

**5.** B　解析：`key` 显示实际使用的索引，`NULL` 代表没用任何索引（通常是全表扫描）。

**6.** B　解析：视图是虚拟表，只保存 SELECT 定义、不存数据；可以像普通表一样 SELECT。含聚合/分组的视图通常不可更新，所以 D 错。

**7.** `START TRANSACTION`；`COMMIT`

**8.** 一致性；隔离性

**9.** B+（B+ 树）

**10.** `INDEX`（完整语句：`CREATE INDEX idx_title ON books(title);`）

**11.** 只读

**12.** 对。MySQL 默认 autocommit=1，每条语句自动提交；若不显式 `START TRANSACTION`，单条语句执行后无法用 ROLLBACK 撤销。

**13.** 错。索引有两个明显代价：占磁盘空间、拖慢 INSERT/UPDATE/DELETE（写操作要维护索引）。所以不能滥用。

**14.** 对。这正是验证索引生效的标准方法：`type` 从 ALL 变 ref、`rows` 变小，说明优化器开始用索引、扫描行数下降。

**15.** 没有事务时，若"A 扣钱 100"执行成功、紧接着程序崩溃，"给 B 加钱 100"没执行，结果就是钱凭空消失了——数据不一致。事务把这两步绑成一个原子单位：要么都成功（COMMIT），要么都撤销（ROLLBACK），不会出现只做一半的中间状态。

**16.** 代价：① 占用额外磁盘空间；② 拖慢写操作（INSERT/UPDATE/DELETE 时要同步维护索引）。不适合建索引的字段例子：区分度低的列，比如"性别"（只有男/女两三种值），建索引后查询仍需扫描大量行，收益很小；或很少出现在 WHERE 里的列。

**17.** 查询视图时，数据库会实时执行视图里保存的那条 SELECT，从底层真实表（books）取数据。视图价值：① 简化复杂查询（封装多表连接/分组统计，以后一句话调用）；② 统一统计口径（大家查同一份定义，结果一致）；③ 安全性（只暴露部分字段，隐藏敏感列）。（答出两点即可）

**18.**
```sql
START TRANSACTION;
UPDATE books SET stock = stock - 3 WHERE book_id = 3;
UPDATE books SET stock = stock + 3 WHERE book_id = 4;
COMMIT;
SELECT book_id, stock FROM books WHERE book_id IN (3, 4);  -- 验证已生效
```

**19.**
```sql
START TRANSACTION;
UPDATE books SET stock = stock - 5 WHERE book_id = 5;
ROLLBACK;  -- 撤销，库存恢复
SELECT book_id, stock FROM books WHERE book_id = 5;  -- 验证：库存与修改前一致
```

**20.**
```sql
CREATE INDEX idx_price ON books(price);
SHOW INDEX FROM books;  -- 结果中应能看到 idx_price 这一行
```

**21.** 预期 `type = ref`（或 `range`，取决于数据分布与优化器判断）、`key = idx_pub_year`、`rows` 明显小于 60。原因：`pub_year = 2017` 是等值条件，且 `idx_pub_year` 已存在，优化器会用它做索引查找而非全表扫描。补充：小表上优化器有时判断"全表扫描更快"而放弃索引，属正常，可用 `FORCE INDEX(idx_pub_year)` 强制验证。

**22.**
```sql
CREATE OR REPLACE VIEW v_tech_books AS
SELECT book_id, title, rating
FROM books
WHERE category = '科技';

SELECT * FROM v_tech_books ORDER BY rating DESC LIMIT 3;
```
