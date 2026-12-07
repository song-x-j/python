# Day27 计划说明：Python ↔ MySQL —— 参数化查询、事务提交回滚、Pandas 读写 MySQL

## 一、今日目标

前三天（Day24–Day26）你都是**直接写 SQL**在 DataGrip 里操作数据库。今天要把数据库接进 Python，这是从"会写 SQL"到"能用程序操作数据"的关键一步，也是后面所有数据分析闭环（读 CSV → 入库 → Pandas 分析 → 可视化 → 报告）的枢纽。

今天搞定三件事：

1. **pymysql 参数化查询**：用 `%s` 占位符代替手写字符串拼接，既防 SQL 注入，又自动处理引号和类型转义。
2. **事务提交与回滚**：在 Python 里用 `conn.commit()` / `conn.rollback()` 控制"要么全成、要么全败"。
3. **Pandas 读写 MySQL**：`pd.read_sql()` 把查询结果直接读成 DataFrame；`to_sql()` 把 DataFrame 写回表。

闭环任务：把本计划**自建**的 15 行图书数据（`Day27/day27_data.csv`）用封装好的工具模块一键入库 → 参数化查询验证 → 事务演示提交/回滚 → Pandas 读回并做简单分组统计。数据完全由本计划生成，**不读取、不依赖豆包时期留下的任何旧文件**（Day22/books_clean.csv、根目录 douban*.csv 等一律不碰）。

> 环境说明：本机目前**未安装 pymysql / pandas**，所以脚本做了双层设计——先用 Python 标准库自带的 `sqlite3` 完整演示"参数化查询 + 事务 + 读回"（任何环境都能跑、有真实产出），再尝试连接 MySQL 跑完整闭环（缺库时给友好提示、不崩溃）。`sqlite3` 的占位符是 `?`，MySQL 的 pymysql 是 `%s`，代码注释里会讲清这个差异。

## 二、知识点讲解

### 1. pymysql 与参数化查询（为什么不能拼字符串）

**pymysql** 是 Python 连接 MySQL 的纯 Python 驱动。基本套路是四步：

```python
import pymysql
conn = pymysql.connect(host="localhost", user="root", password="xxx", database="test", charset="utf8mb4")
cursor = conn.cursor()          # 拿到游标，靠它执行 SQL
cursor.execute("SELECT * FROM books WHERE title = %s", ("史记",))  # 参数化查询
rows = cursor.fetchall()        # 取回所有结果
cursor.close()
conn.close()
```

**参数化查询**是把 SQL 里变化的值用占位符（MySQL 里是 `%s`）代替，真正的值通过第二个参数传进去，由驱动负责安全地"填"进去：

```python
# ❌ 错误示范：字符串拼接（有 SQL 注入风险）
sql = "SELECT * FROM books WHERE title = '" + title + "'"
# 如果用户输入：史记' OR '1'='1  →  SQL 变成 WHERE title='史记' OR '1'='1'，把全表都查出来了

# ✅ 正确示范：参数化（占位符 + 参数元组）
cursor.execute("SELECT * FROM books WHERE title = %s", (title,))
# 驱动会把参数当"纯数据"处理，里面的引号、OR 等都被转义，不再是 SQL 语法
```

关键点：

- 占位符写 `%s`，**不管这个参数是字符串、数字还是日期**，都用 `%s`（这是 pymysql 的约定，不是 Python 的 `%` 格式化）。
- 参数必须传**元组**，`("史记",)` 末尾那个逗号不能少（单个元素构成元组）；多参数就是 `("史记", 2015)`。
- `execute()` 一次执行一条；批量插入用 `executemany(sql, [(...), (...), ...])`，更快。
- 除了防注入，参数化还省去手动处理引号转义的麻烦，中文字段、带单引号的书名都能正确入库。
- **表名、列名不能参数化**（占位符只能代替"值"）。如果表名来自用户，要用白名单校验。

### 2. 事务提交与回滚（Python 里怎么控制）

你在 Day26 学过 SQL 层面的 `START TRANSACTION / COMMIT / ROLLBACK`。在 pymysql 里对应关系是：

| SQL 层面 | Python/pymysql 层面 | 说明 |
|---|---|---|
| `START TRANSACTION` | `conn.begin()` 或默认隐式开启 | pymysql 连接默认 autocommit=False，执行第一条 DML 就隐式开启事务 |
| `COMMIT` | `conn.commit()` | 确认提交，改动落库 |
| `ROLLBACK` | `conn.rollback()` | 撤销本次事务所有未提交的改动 |

标准写法是 **try / except / else / finally**：

```python
try:
    cursor.execute("UPDATE books SET stock = stock - 1 WHERE book_id = %s", (1,))
    cursor.execute("UPDATE books SET stock = stock + 1 WHERE book_id = %s", (2,))
    conn.commit()                     # 两步都成功 → 提交
except Exception as e:
    conn.rollback()                   # 中间任何一步出错 → 整体回滚，回到起点
    print("出错已回滚:", e)
finally:
    cursor.close()                    # 无论成功失败都释放资源
    conn.close()
```

**最容易踩的坑**：pymysql 默认**不自动提交**。你 `execute()` 完如果忘了 `conn.commit()` 就关闭连接，改动会被**自动回滚**（MySQL 的行为：连接断开时未提交事务回滚）。所以"增删改之后一定要 commit"是铁律。

优化：批量插入时 `executemany` 一条条循环 commit 很慢（每条都要写磁盘），正确做法是**循环插入、最后一次 commit**——这正好利用了事务的原子性和效率。

### 3. Pandas 读写 MySQL（把查询结果直接变成 DataFrame）

**读**：`pd.read_sql(sql, con=conn)` 执行 SQL 并把结果集转成 DataFrame，列自动变成 DataFrame 的列名。

```python
import pandas as pd
df = pd.read_sql("SELECT * FROM books WHERE category = %s", conn, params=("计算机",))
print(df.head())
```

**写**：`DataFrame.to_sql(name, con, if_exists='append', index=False)` 把 DataFrame 写进表。

```python
df.to_sql("books_copy", con=engine, if_exists="append", index=False)
```

几个要点：

- `if_exists` 三种取值：`fail`（表存在就报错，默认）、`replace`（先删表再建）、`append`（追加数据）。**生产上慎用 replace**，会连表结构一起删掉。
- `index=False`：不要把 DataFrame 的行索引当一列写进数据库（否则多出一列 `index`）。
- 新版 pandas 官方推荐用 **SQLAlchemy 的 engine** 作为 `con`，直接传 pymysql 连接会报警告；但 Python 3.7 时代常见的 pandas 1.x 直接传 DBAPI 连接仍可用。本脚本两种都做了兜底说明。
- 读回之后就能接上你学过的 Pandas 分析：`df.groupby("category")["rating"].mean()` 一句话出分组统计。

**连接串写法**（SQLAlchemy）：

```python
from sqlalchemy import create_engine
engine = create_engine("mysql+pymysql://root:root123456@localhost:3306/day27?charset=utf8mb4")
```

## 三、闭环实战任务

1. 运行 `day27_mysql_tool.py`：
   - **第一部分（纯标准库，必跑）**：用 `sqlite3` 演示参数化查询如何防注入、事务的 commit/rollback、以及把数据读回成"行字典"；
   - **第二部分（需 pymysql/pandas）**：读自建 `day27_data.csv` → 建库 `day27` → 用封装的 `DbTool` 一键建表并批量入库 → 参数化查询 → 库存调拨事务演示提交/回滚 → `pd.read_sql()` 读回 → `groupby` 分组统计。
2. 打开 `day27_schema.sql` 在 DataGrip 里跑一遍，看懂建表、事务、以及"参数化在 Python 里做"的注释说明。
3. 验收：工具模块能稳定增删改查；事务回滚后库存恢复原值；Pandas 能读回数据并输出每个类别的平均评分。

## 四、DataGrip / 环境怎么用

1. 确认 MySQL 已启动（localhost:3306，root / root123456），数据库 `day27` 由脚本自动创建。
2. 想跑 MySQL 完整闭环：先 `pip install pymysql pandas sqlalchemy`，再运行 `day27_mysql_tool.py`。
3. 没装也没关系：脚本第一部分用 `sqlite3` 演示，照样能学参数化查询和事务。
4. 双击 `day27_schema.sql`，右上角选 `day27` 库执行，能看到建表语句和事务演示。

## 五、验收标准

- [ ] 能说清"字符串拼接为什么有 SQL 注入风险"，并写出参数化查询的正确写法（`%s` + 元组）。
- [ ] 知道 pymysql 默认不自动提交，增删改后必须 `conn.commit()`；能写出 try/except 里 rollback 的标准结构。
- [ ] 能用 `pd.read_sql()` 读回数据，并说出 `to_sql()` 里 `if_exists` 三个取值的区别。
- [ ] 跑通"CSV 一键入库 → Pandas 读回 → 分组统计"闭环，事务回滚后数据恢复原值。

## 六、每日 LeetCode

**LeetCode 26 · 删除有序数组中的重复项（简单）**

> 给你一个**升序排列**的数组 `nums`，请你**原地**删除重复出现的元素，使每个元素只出现一次，返回删除后数组的新长度。元素的相对顺序应保持一致。
>
> 必须**原地**修改输入数组，并使用 O(1) 额外空间。
>
> 例 1：`nums = [1, 1, 2]` → 返回 `2`，数组前两个元素为 `[1, 2]`
> 例 2：`nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]` → 返回 `5`，前五个元素为 `[0, 1, 2, 3, 4]`

**为什么今天做这道题**：今天的核心动作是"把外部数据清洗后入库"，而入库最常见的清洗就是**去重**（SQL 里的 `DISTINCT`、Pandas 里的 `drop_duplicates()`）。这道题就是"去重"的最小算法模型，而且要求 O(1) 空间、原地操作——和数据库"就地维护、不额外搬数据"的思路一脉相承。把它吃透，后面学 `drop_duplicates()` 你会一眼看穿本质。

**思路（双指针）**：

1. 慢指针 `i` 表示"下一个不重复元素应该放置的位置"，初始 `i = 0`（第一个元素肯定保留）。
2. 快指针 `j` 从 1 开始向后扫描整个数组。
3. 若 `nums[j] != nums[i]`，说明发现了新元素：把它写到 `i + 1` 位置，然后 `i += 1`。
4. 若相等，说明是重复元素，`j` 继续往前走、什么都不做。
5. 扫描结束，前 `i + 1` 个元素就是去重结果，返回 `i + 1`。

因为数组有序，相同元素必然相邻，所以只要和"已保留的最后一个"比就够了，不需要额外集合记录——这正是 O(1) 空间的关键。

```python
def remove_duplicates(nums):
    if not nums:                        # 边界：空数组直接返回 0
        return 0
    i = 0                               # 慢指针：新元素该放的位置
    for j in range(1, len(nums)):       # 快指针：从头扫到尾
        if nums[j] != nums[i]:          # 遇到和已保留元素不同的值
            i += 1                      # 慢指针前进一格
            nums[i] = nums[j]           # 把新值写到慢指针位置（原地覆盖）
    return i + 1                        # 新长度 = 最后一个有效下标 + 1


nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]
length = remove_duplicates(nums)
print(length)                           # 5
print(nums[:length])                    # [0, 1, 2, 3, 4]
```

**复杂度**：时间 O(n)（快指针扫一遍），空间 O(1)（只用了两个指针变量）。

**和今天的呼应**：SQL 的 `SELECT DISTINCT title FROM books` 与 Pandas 的 `df.drop_duplicates()` 做的正是同一件事，只不过它们在底层帮你完成了这个"比较 + 覆盖"的过程。理解原理，才知道什么时候该去重、去重会不会打乱顺序。

## 七、今日文件（生成时若同名已存在则跳过并在本文件注明）

- `day27_计划说明.md`（本文件）
- `day27_data.csv`：本计划自建数据源（15 行图书数据，9 个字段，供入库与分析）
- `day27_mysql_tool.py`：封装 `DbTool` 工具模块 + 参数化查询 + 事务 + Pandas 读回（开头大段知识点讲解，逐行中文注释，含 sqlite3 降级演示）
- `day27_schema.sql`：建库建表 + 事务演示 + 参数化查询说明（带注释讲解）
- `day27_练习.md`：配套随堂习题（覆盖全部知识点，含参考答案与解析）
- `day27_homework.md`：课后综合作业

> 跳过说明：本次为首次生成，Day27 目录原不存在，以上文件均为新建，无同名文件被跳过。
