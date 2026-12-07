# Day27 配套练习：pymysql 参数化查询 / 事务提交回滚 / Pandas 读写 MySQL

> 针对今天**每个知识点**的随堂练习，题型含选择 / 填空 / 判断 / 简答 / 代码改错 / 实操。
> 与 `day27_homework.md`（课后综合作业）分工不同：这里重**单项概念与技能点**，作业重**综合闭环与迁移**。
> 数据表：`day27.books`（由本计划自建的 15 行数据导入），本地演示用 `sqlite3` 内存库。
> 建议先自己做，再看文末参考答案与解析。

---

## 一、选择题（单选）

**1.** pymysql 中参数化查询使用的占位符是？
- A. `?`
- B. `%s`
- C. `{}`
- D. `:name`

**2.** 关于 SQL 字符串拼接（`"... WHERE title = '" + title + "'"`），说法正确的是？
- A. 比参数化更安全
- B. 用户输入含引号时可能改变 SQL 语义，造成注入
- C. 无法执行
- D. 只能用于中文

**3.** pymysql 连接的 `autocommit` 默认值是？
- A. `True`
- B. `False`
- C. 取决于操作系统
- D. 由 MySQL 版本决定，Python 管不了

**4.** 事务执行到一半抛异常，为保证数据一致，应该调用？
- A. `conn.commit()`
- B. `conn.rollback()`
- C. `conn.close()`
- D. 什么都不做

**5.** `pd.read_sql()` 的作用是？
- A. 把 DataFrame 写进数据库
- B. 把 SQL 查询结果读成 DataFrame
- C. 建表
- D. 提交事务

**6.** `df.to_sql(..., if_exists='append', index=False)` 中 `index=False` 表示？
- A. 不写索引列到数据库
- B. 表不存在就报错
- C. 先删表再建
- D. 不提交事务

**7.** sqlite3 的参数化占位符是？
- A. `%s`
- B. `?`
- C. `$1`
- D. `@p`

---

## 二、填空题

**8.** pymysql 中拿游标用 `conn.______()`；执行 SQL 用 `cursor.______()`；取所有结果用 `cursor.______()`。

**9.** 参数化查询写法：`cursor.execute("SELECT * FROM books WHERE title = %s", (______,))`。

**10.** 增删改后必须调用 `conn.______()` 才会真正落库；出错时用 `conn.______()` 撤销。

**11.** 批量插入用 `cursor.______(sql, [(...), (...)] )`，比循环 `execute` 更快。

**12.** `to_sql` 的 `if_exists` 三个取值是 `fail`、`______`、`append`。

**13.** 占位符只能代替 SQL 中的"______"，不能代替表名或列名。

---

## 三、判断题（对 / 错）

**14.** 参数化查询里，字符串、整数、日期三种类型的参数都要写 `%s`。（  ）

**15.** 只要执行了 `UPDATE` 语句，即使从不调用 `commit()`，改动也会永久保存。（  ）

**16.** 参数化查询能防注入，是因为把用户输入当"纯数据"处理，引号等字符被转义。（  ）

**17.** `pd.read_sql()` 只能读 MySQL，不能读 sqlite3 连接。（  ）

**18.** `to_sql(if_exists='replace')` 会先删掉原表再重建，生产环境要慎用。（  ）

---

## 四、简答题

**19.** 用自己的话说清楚：为什么"字符串拼接 SQL"有注入风险，而"参数化查询"能防住？请各写一个例子（可照着今天的 `史记' OR '1'='1` 讲）。

**20.** 批量插入 1000 行数据时，为什么推荐"循环 executemany + 最后 commit 一次"，而不是"每插一行 commit 一次"？从**效率**和**原子性**两个角度回答。

**21.** `pd.read_sql()` 和 `df.to_sql()` 分别解决什么问题？`if_exists` 的三种取值各适合什么场景？

---

## 五、代码改错（每题都有错，指出并改正）

**22.** 下面代码有 3 处错误，请指出来：

```python
import pymysql
conn = pymysql.connect(host="localhost", user="root", password="root123456", database="day27")
cursor = conn.cursor()
title = "史记"
cursor.execute("SELECT * FROM books WHERE title = %s", title)   # 错误1
rows = cursor.fetchone()                                        # 错误2：想取所有行
conn.close()                                                    # 错误3：少了什么？
```

**23.** 下面这段"事务"写法有问题，会导致中途出错时数据处于半更新状态，请改正：

```python
try:
    cursor.execute("UPDATE books SET stock = stock - 1 WHERE book_id = %s", (1,))
    cursor.execute("UPDATE books SET stock = stock + 1 WHERE book_id = %s", (2,))
except Exception as e:
    print("出错：", e)
finally:
    cursor.close()
    conn.close()
```

---

## 六、实操题（可打开 Python 写几行验证）

**24.** 用今天封装的 `DbTool`（或直接用 pymysql）写一段代码：查询评分 `rating >= 9.0` 的图书，按评分降序，打印书名和评分。要求**必须用参数化查询**。

**25.** 用 sqlite3 内存库做一个实验：插入一条 `title` 含**单引号**的书名（如 `A'BC`），先用字符串拼接查（预期失败或报错），再用参数化查（预期成功）。把两种结果各打印一行，并说明原因。

---

---

## 参考答案与解析

**1. B**。`%s` 是 pymysql 的占位符，且**不管什么类型**都用 `%s`；`?` 是 sqlite3 的占位符（第 7 题）。

**2. B**。拼接会把用户输入的引号当成 SQL 语法的一部分，从而篡改查询条件；参数化则把输入当数据。

**3. B**。pymysql 默认 `autocommit=False`，必须显式 `commit()`；这也是"忘了 commit 改动丢失"的根源。

**4. B**。`rollback()` 撤销本次事务所有未提交的改动，保证原子性。`commit()` 是确认生效，与出错场景相反。

**5. B**。`pd.read_sql(sql, conn)` 执行 SQL 并把结果集转成 DataFrame；写回用 `to_sql()`。

**6. A**。`index=False` 表示不要把 DataFrame 的行索引当成一列写进数据库，避免多出一列无意义的 `index`。

**7. B**。sqlite3 用 `?`；pymysql 用 `%s`。这就是脚本里 `INSERT_SQL.replace("%s", "?")` 的原因。

**8.** `cursor()`；`execute()`；`fetchall()`。

**9.** `"史记"`。注意写成 `("史记",)`——单个元素的元组，逗号不能少；若只写 `("史记")` 那只是字符串。

**10.** `commit()`；`rollback()`。

**11.** `executemany`。

**12.** `replace`。三种取值：`fail`（默认，表存在报错）、`replace`（删表重建）、`append`（追加）。

**13.** 值（或"数据"）。表名、列名不能参数化，需来自用户时用白名单校验。

**14. 对**。pymysql 的占位符统一是 `%s`，驱动会根据 Python 对象的类型自动转换，不需要 `%d`、`%f`。

**15. 错**。未提交的事务在连接断开时会被 MySQL 自动回滚，改动丢失。增删改后务必 `commit()`。

**16. 对**。这正是参数化防注入的本质：特殊字符被当作普通字符串内容，不再具备 SQL 语法含义。

**17. 错**。pandas 的 `read_sql` 接受任何 DBAPI 连接（含 sqlite3），脚本里的本地演示就是用 sqlite3 读的。

**18. 对**。`replace` 会连表结构一起删掉重建，可能丢失索引、约束和权限，生产环境慎用，一般选 `append`。

**19.** 参考要点：拼接时 `WHERE title = '史记' OR '1'='1'` 中，`OR '1'='1'` 恒真，导致查出全表甚至能拼接 `DROP TABLE`；参数化时整个字符串是"要匹配的值"，数据库会按字面量处理引号，恶意内容无法改变 SQL 结构。

**20.** 参考要点：**效率**上，每次 commit 都要写事务日志/刷盘，1000 次 commit 远慢于 1 次；**原子性**上，一次事务内批量插入，中途失败可整体 rollback，不会出现"插了一半"的脏数据；分批提交则失败时前几批已落库，无法整体撤销。

**21.** 参考要点：`read_sql` 把 SQL 结果读成 DataFrame（数据库→内存分析）；`to_sql` 把 DataFrame 写回表（分析结果→持久化）。`fail` 适合"不能覆盖已有数据"的保护场景；`replace` 适合临时表/测试；`append` 适合追加新数据。

**22.** 三处错误及改正：
- 错误1：参数必须是元组，`("史记",)`，不能是裸字符串 `title`（pymysql 会报参数类型错误）。
- 错误2：想取所有行应用 `cursor.fetchall()`；`fetchone()` 只取第一行。
- 错误3：查询虽不改数据，但规范上应先 `cursor.close()` 再 `conn.close()`；若有增删改则必须在关闭前 `conn.commit()`。

```python
cursor.execute("SELECT * FROM books WHERE title = %s", (title,))
rows = cursor.fetchall()          # 取所有行
cursor.close()                    # 先关游标
conn.close()                      # 再关连接
```

**23.** 缺少 `commit()` 和 `rollback()`。改正：

```python
try:
    cursor.execute("UPDATE books SET stock = stock - 1 WHERE book_id = %s", (1,))
    cursor.execute("UPDATE books SET stock = stock + 1 WHERE book_id = %s", (2,))
    conn.commit()                 # 两步都成功才提交
except Exception as e:
    conn.rollback()               # 出错整体回滚，不能只 print
    print("出错已回滚：", e)
finally:
    cursor.close()
    conn.close()
```

**24.** 参考代码（sqlite3 版，MySQL 把 `?` 换成 `%s` 即可）：

```python
threshold = 9.0
rows = db.query(
    "SELECT title, rating FROM books WHERE rating >= ? ORDER BY rating DESC",
    (threshold,),                       # 参数化：阈值当值传入
)
for r in rows:
    print(r["title"], r["rating"])
```

关键点：阈值也用占位符，不要拼进 SQL 字符串。

**25.** 参考要点：拼接生成的 SQL 变成 `WHERE title = 'A'BC'`，引号提前闭合导致 SQL 语法错误（或被注入）；参数化时 `A'BC` 整体作为一个字符串值，能被正确查到。原因同第 19 题——参数化把输入当纯数据，驱动负责转义。

> 做完记得对照 `day27_homework.md` 做综合闭环：一键入库 → 事务 → Pandas 读回分组统计。
