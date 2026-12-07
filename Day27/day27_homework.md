# Day27 课后作业：Python ↔ MySQL 综合闭环

> 数据：`day27.books` 表（由本计划自建的 `day27_data.csv` 一键入库，15 行图书）。
> 本地无 MySQL 时可用 `day27_mysql_tool.py` 里的 `DbTool` + sqlite3 内存库完成。
> 建议先自己在 DataGrip / Python 里写，写不出来再看下方参考答案。
> 与 `day27_练习.md`（单项随堂练习）分工不同：这里侧重**综合闭环**与**把知识迁移到新场景**。

---

## 一、基础题（必做）

**1. 封装增删改工具函数**：在 `DbTool` 基础上写三个函数 `add_book(...)`、`update_stock(book_id, delta)`、`delete_book(book_id)`，要求：
   - 全部用**参数化查询**；
   - 每个函数内部用 try/except/finally，出错回滚、成功提交、最后释放资源；
   - 写一段调用示例：新增一本自己编的书 → 给它库存 +10 → 再删掉，每步查询验证。

**2. 事务原子性验证**：设计一个"库存调拨"事务：从 `book_id=3` 减 8、给 `book_id=4` 加 8。
   - 先执行并用 `ROLLBACK` 结尾，查询验证两本书库存都**没变**；
   - 再执行并用 `COMMIT` 结尾，查询验证两本书库存**确实变了**；
   - 最后把库存调回原值，保证数据可复现。
   - 用文字说明：如果只执行第一笔 UPDATE 就抛异常且没 rollback，会发生什么？

**3. Pandas 读回与分组统计**：用 `pd.read_sql()` 读回 `books` 全表为 DataFrame，然后：
   - 打印形状、列名、前 3 行；
   - 按 `publisher`（出版社）分组，统计每个出版社的**图书数量**和**平均价格**（保留 2 位小数）；
   - 筛选出平均价格 > 50 的出版社。
   - 说明：`if_exists='replace'` 和 `if_exists='append'` 在把统计结果 `to_sql` 写回时的区别，你会选哪个？

---

## 二、拓展题（选做，迁移到新场景）

**4. 性能与原子性实验**：用 sqlite3 内存库插入 500 行数据，分别用两种方式计时：
   - 方式 A：循环 `execute` 一行 + 每行 `commit()` 一次；
   - 方式 B：`executemany` 一次 + 最后 `commit()` 一次。
   打印两者耗时，并用今天学的知识解释差异（提示：commit 涉及写盘/事务日志）。

**5. 安全的模糊搜索**：写函数 `safe_search(keyword)`，用参数化查询实现 `title LIKE '%关键词%'` 的搜索。提示：Python 里传的参数是 `("%" + keyword + "%",)`，SQL 里写 `WHERE title LIKE ?`（sqlite3）或 `%s`（MySQL）。再加一步：如果 keyword 本身包含 `%` 或 `_`（LIKE 的通配符），你会怎么处理，避免用户搜出意外结果？

---

## 三、Python 综合（把闭环串起来）

**6.** 今天封装的 `DbTool` 实现了 `__enter__` / `__exit__`（上下文管理器）。请回答并写代码：
   - 用 `with DbTool(conn) as db:` 的写法重写一次"新增一本书 + 查询验证"，说明：
     - 代码块正常结束时，`__exit__` 做了什么？
     - 代码块中抛异常时，`__exit__` 又做了什么？
     - 为什么 `__exit__` 最后要 `return False`？
   - 思考：如果 `with` 块里你**手动**调用了 `db.commit()`，`__exit__` 还会再 commit 一次，这有问题吗？（提示：重复 commit 空事务是否安全）

**7. LeetCode 加练**：在 LeetCode 26（原地删除有序数组重复项）基础上，如果不允许修改原数组、允许 O(n) 额外空间，请用 `set` 或字典写一个新的去重函数 `dedup_keep_order(nums)`，要求**保持元素原有顺序**。然后对比：两种解法各适合什么场景？为什么数据库去重（`DISTINCT`）通常不能保证顺序？

---

---

## 参考答案（做完再看）

**1.** 参考实现（sqlite3 / pymysql 通用，占位符按需替换）：

```python
def add_book(db, book_id, title, author, publisher, category, price, rating, pub_year, stock):
    sql = ("INSERT INTO books (book_id,title,author,publisher,category,price,rating,pub_year,stock) "
           "VALUES (?,?,?,?,?,?,?,?,?)")   # MySQL 时把 ? 换成 %s
    try:
        db.execute(sql, (book_id, title, author, publisher, category,
                         price, rating, pub_year, stock))
        db.commit()                         # 成功 -> 提交
        print("新增成功")
    except Exception as e:
        db.rollback()                       # 出错 -> 回滚
        print("新增失败已回滚：", e)

def update_stock(db, book_id, delta):
    try:
        db.execute("UPDATE books SET stock = stock + ? WHERE book_id = ?", (delta, book_id))
        db.commit()
    except Exception as e:
        db.rollback()
        print("更新失败已回滚：", e)

def delete_book(db, book_id):
    try:
        db.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
        db.commit()
    except Exception as e:
        db.rollback()
        print("删除失败已回滚：", e)

# 调用示例
add_book(db, 99, "我的测试书", "我", "自建出版社", "测试", 10.0, 8.0, 2026, 0)
update_stock(db, 99, 10)
print(db.query("SELECT stock FROM books WHERE book_id = ?", (99,)))  # [{'stock': 10}]
delete_book(db, 99)
```

要点：三处都用了参数化；try 里成功 commit、except 里 rollback、finally 可再关资源。

**2.** 参考代码：

```python
b3 = db.query("SELECT stock FROM books WHERE book_id = ?", (3,))[0]["stock"]
b4 = db.query("SELECT stock FROM books WHERE book_id = ?", (4,))[0]["stock"]

# 场景 A：回滚
db.execute("UPDATE books SET stock = stock - 8 WHERE book_id = ?", (3,))
db.execute("UPDATE books SET stock = stock + 8 WHERE book_id = ?", (4,))
db.rollback()
assert db.query("SELECT stock FROM books WHERE book_id = ?", (3,))[0]["stock"] == b3
assert db.query("SELECT stock FROM books WHERE book_id = ?", (4,))[0]["stock"] == b4
print("回滚后库存未变，OK")

# 场景 B：提交
db.execute("UPDATE books SET stock = stock - 8 WHERE book_id = ?", (3,))
db.execute("UPDATE books SET stock = stock + 8 WHERE book_id = ?", (4,))
db.commit()
print("提交后已变化：", b3, "->", db.query("SELECT stock FROM books WHERE book_id = ?", (3,))[0]["stock"])

# 恢复原值
db.execute("UPDATE books SET stock = ? WHERE book_id = ?", (b3, 3))
db.execute("UPDATE books SET stock = ? WHERE book_id = ?", (b4, 4))
db.commit()
```

文字回答：若第一笔 UPDATE 后抛异常且没 rollback，该事务处于"未提交"状态——连接不关则数据对其他会话不可见但占用锁；一旦连接异常断开，MySQL 会自动回滚。若中间误调了 commit，则会造成"3 减了、4 没加"的不一致状态，破坏原子性。

**3.** 参考代码：

```python
df = pd.read_sql("SELECT * FROM books", conn)   # sqlite3 连接；MySQL 用 pymysql 连接
print(df.shape, df.columns.tolist())
print(df.head(3))
stats = df.groupby("publisher").agg(
    book_count=("book_id", "count"),
    avg_price=("price", "mean"),
).round(2)
print(stats[stats["avg_price"] > 50])
```

`if_exists` 选择：`replace` 会删表重建（连字段、索引、约束一起丢），`append` 只追加数据。写统计结果这种"每次全量刷新"的场景，若表是临时结果表可用 `replace`；若是历史流水/正式表应选 `append`（或先按主键去重再追加），避免误删。

**4.** 参考要点：方式 B 明显更快。原因：每次 `commit()` 都要触发事务日志写入与刷盘（持久化保证），500 次 commit 的 I/O 开销远大于 1 次；`executemany` 还减少了 SQL 解析与网络往返次数。原子性上，B 处在同一事务内，中途失败可整体 rollback；A 已提交的行无法撤回。

**5.** 参考代码：

```python
def safe_search(db, keyword):
    pattern = "%" + keyword + "%"          # 拼出 LIKE 模式，但整体作为参数传入
    return db.query("SELECT title FROM books WHERE title LIKE ?", (pattern,))

print(safe_search(db, "Python"))
```

关于 `%` / `_`：它们是 LIKE 的通配符，若用户想**字面**搜索这些字符，需要转义（MySQL 里用 `ESCAPE '\'`，把 `%` 改成 `\%`、`_` 改成 `\_`），否则会把 `%` 当通配符搜出全部行。这也是"参数化只保证不当 SQL 语法执行、但不改变 LIKE 自身语义"的例子。

**6.** 参考要点：
- 正常结束：`__exit__` 里 `exc_type` 为 None → 执行 `conn.commit()` 提交，再 `close()` 释放资源。
- 抛异常：`exc_type` 非空 → 执行 `conn.rollback()` 回滚，再 `close()`。
- `return False` 表示不吞掉异常，让异常继续向外抛出，调用方仍能感知错误（若返回 True 则异常被静默吃掉，很难排查）。
- 手动 commit 后再由 `__exit__` commit 一次：对 pymysql/sqlite3 而言，提交一个**空事务**是无害的（没有待提交改动），不会报错；但规范上建议二选一，避免重复操作造成混淆。

```python
with DbTool(conn) as db:
    db.execute("INSERT INTO books (...) VALUES (...)", (...))
    print(db.query("SELECT title FROM books WHERE book_id = ?", (99,)))
# 离开 with 自动 commit + close
```

**7.** 参考代码：

```python
def dedup_keep_order(nums):
    seen = set()                            # 记录已经出现过的元素
    result = []                             # 保序的结果
    for x in nums:                          # 按原顺序遍历
        if x not in seen:                   # 第一次遇到才保留
            seen.add(x)
            result.append(x)
    return result                           # 返回新列表，不改原数组

print(dedup_keep_order([3, 1, 3, 2, 1]))    # [3, 1, 2]
```

对比：LeetCode 26 的原地双指针版**省空间**（O(1)），但要求数组有序、且会修改原数组；`set` 版**不要求有序、不改原数组、更好理解**，代价是 O(n) 额外空间。数据库 `DISTINCT` 的语义是"去重"，SQL 标准并未规定返回顺序，优化器可能按哈希或排序的不同路径执行，所以用 `DISTINCT` 时应该配 `ORDER BY` 才能得到确定顺序。
