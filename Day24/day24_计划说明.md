# Day24 计划说明：MySQL 补强① —— 函数与约束

## 一、今日目标

你已经学完 MySQL 的 DDL / DML / DQL / DCL 四条主线（课程到第 26 集 DCL 小结），今天开始补两块实战里天天用、但入门课常讲得很快的东西：

1. **内置函数**：字符串函数、数值函数、日期函数——用函数直接在 SQL 里处理字段，少写很多 Python 代码。
2. **约束**：主键、非空、唯一、外键、检查——让数据库自己帮你保证数据质量，而不是靠人肉检查。

闭环任务：把本计划自建的图书数据（`Day24/book_data.csv`，27 本中外名著）建成**规范的表结构**（出版社表 + 图书表），用 SQL 函数处理字段并查询，全程可在 DataGrip 里验证。数据完全由本计划生成，不依赖豆包时期的任何旧文件。

## 二、知识点讲解

### 1. 字符串函数（处理书名、作者、出版社）

| 函数 | 作用 | 例子 |
|---|---|---|
| `CONCAT(a,b,...)` | 拼接字符串 | `CONCAT('《',title,'》')` |
| `LEFT(s,n)` / `RIGHT(s,n)` | 取左/右 n 个字符 | `LEFT(title,4)` |
| `SUBSTRING(s,pos,len)` | 从 pos 截取 len 个字符 | `SUBSTRING(phone,8,4)` |
| `REPLACE(s,old,new)` | 替换 | `REPLACE(raters,'人评价','')` |
| `TRIM(s)` | 去首尾空格 | `TRIM(author)` |
| `CHAR_LENGTH(s)` | 字符数 | `CHAR_LENGTH(title)` |

### 2. 数值函数（处理评分、人数、价格）

| 函数 | 作用 | 例子 |
|---|---|---|
| `ROUND(x,n)` | 四舍五入保留 n 位 | `ROUND(AVG(rating),2)` |
| `CEIL(x)` / `FLOOR(x)` | 向上 / 向下取整 | `CEIL(9.1)` → 10 |
| `ABS(x)` | 绝对值 | `ABS(-5)` → 5 |
| `AVG/SUM/MAX/MIN/COUNT` | 聚合统计 | `COUNT(*)` |

### 3. 日期函数（处理出版日期）

| 函数 | 作用 | 例子 |
|---|---|---|
| `YEAR(d)` / `MONTH(d)` | 取年 / 月 | `YEAR(pub_date)` |
| `DATE_FORMAT(d,fmt)` | 按格式输出 | `DATE_FORMAT(pub_date,'%Y年%m月')` |
| `STR_TO_DATE(s,fmt)` | 字符串转日期 | 把 `1982-3` 转成日期 |
| `NOW()` / `CURDATE()` | 当前时间 / 当前日期 | 记录入库时间 |

### 4. 五类约束（今天的核心）

- **主键 PRIMARY KEY**：唯一标识一行，自带非空 + 唯一。每张表都该有。
- **非空 NOT NULL**：这个字段必须有值，比如书名不能为空。
- **唯一 UNIQUE**：不允许重复，比如出版社名、书名+出版社组合。
- **外键 FOREIGN KEY**：子表字段指向父表主键，比如书的 `publisher_id` 指向出版社表，保证不出现"不存在的出版社"。
- **检查 CHECK**：字段值必须满足条件，比如评分 0~10。注意 MySQL 8.0.16 之前 CHECK 会被解析但忽略。

**为什么规范建表？** 不建约束的话，脏数据（重复书、评分 99 分、不存在的出版社）都能插进去，后面分析全乱。约束就是让数据库替你守门。

## 三、闭环实战任务

1. 运行 `day24_mysql_func.py`：自动建库、建表、把 `Day22/books_clean.csv` 清洗后导入 MySQL。
2. 打开 `day24_books_schema.sql` 在 DataGrip 里跑一遍，看懂每条约束和函数查询。
3. 用函数查询：拼接书名、算平均分、按年份分组、格式化出版日期。

## 四、DataGrip 怎么用（今天开始用起来）

1. 打开 DataGrip → 新建数据源 MySQL → 填 `localhost:3306`，用户 `root`，密码 `root123456`。
2. 连上后能看到 `day24` 库和 `publisher` / `books` 两张表。
3. 双击打开 `day24_books_schema.sql`，右上角选 `day24` 库，点执行（Ctrl+Enter/Run），能直接看到函数查询结果。
4. 以后 SQL 在 DataGrip 写和验证，Python 负责自动化导入——两边连的是同一个库，数据互通。

## 五、验收标准

- [ ] `day24` 库建好，有 `publisher`、`books` 两张表，约束齐全。
- [ ] 数据成功导入，`books` 表无空书名、评分都在 0~10。
- [ ] 能跑通至少 4 个函数查询（拼接 / 平均分 / 年份 / 日期格式化）。
- [ ] 在 DataGrip 里能看到这些数据。

## 六、每日 LeetCode

**LeetCode 9 · 回文数（简单）**

> 判断一个整数是否是回文数。例：121 是；-121 不是；10 不是。

对应知识点：数字与字符串转换、字符串反转——和今天"用函数处理字段"呼应。

思路：负数直接 false；转成字符串，和它的反转比较是否相等。

```python
def is_palindrome(x):
    s = str(x)              # 数字转字符串
    return s == s[::-1]     # 和反转后的自己比较

print(is_palindrome(121))   # True
print(is_palindrome(-121))  # False
```

## 七、今日文件

- `day24_计划说明.md`（本文件）
- `day24_books_schema.sql`：建表 + 约束 + 函数查询（带注释）
- `day24_mysql_func.py`：清洗 CSV → 入库 → 函数查询（带逐行注释）
- `book_data.csv`：本计划自建数据源（27 本图书，字段：书名/作者/评分/评价人数/价格/出版年份/出版社/出版日期）
- `day24_homework.md`：课后作业
