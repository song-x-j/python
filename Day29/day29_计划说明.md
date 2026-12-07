# Day29 计划说明：Pandas 基础 —— Series / DataFrame / loc / iloc / 缺失值 / 重复值 / 类型转换

## 一、今日目标

Day28 你用 NumPy 学会了"整块数组一次性运算"，知道了 `dtype`、布尔索引、广播和向量化。但真实业务数据几乎都是**表格**：有列名、有不同类型、有缺失、有重复、有脏字符串。这正是 Pandas 的主场。

如果说 NumPy 的 ndarray 是"一块同质的数据"，那 Pandas 就是"给这块数据贴上行标签和列标签，并提供一整套表格操作工具"。今天只打基础，不追求花哨：

1. **Series 与 DataFrame**：两种核心数据结构怎么创建、怎么看属性、怎么取列。
2. **loc / iloc**：一个按"标签"取，一个按"位置"取——这是 Pandas 最容易混淆也最常考的一组操作。
3. **缺失值**：`isna` / `notna` 找出来，`dropna` / `fillna` 处理掉，知道什么时候该删、什么时候该填。
4. **重复值**：`duplicated` 查、`drop_duplicates` 删，关键是先定义"什么叫重复"。
5. **类型转换**：`astype` 与 `pd.to_numeric(errors="coerce")`，把 `"1,234"`、`"未知"`、`" 8.8 "` 这类脏字符串变成能算的数值。

**闭环实战任务**：对 `Day29/day29_data.csv`（本计划自建的 24 行图书数据）做一次完整的"Pandas 基础清洗"——识别并填缺失、按 `book_id` 去重、把字符串数字转成真正的数值、用 `loc` / `iloc` 抽取数据，输出干净数据集 `day29_clean.csv`，并完成 MySQL 入库准备、简单分析与文字报告。

> **数据源原则**：代码只读当天自建的 `day29_data.csv`，**不读取、不引用豆包时期的任何旧数据文件**（`Day22/books_clean.csv`、根目录 `douban*.csv`、`douban.csv` 等一律不碰）。
>
> **环境说明**：本机目前**未安装 pandas / pymysql / matplotlib**。脚本采用双层设计——检测到 pandas 就跑完整的 Pandas 流程；没装则用**标准库降级演示**完成同样的清洗逻辑并输出报告，同时给出友好安装提示，绝不直接崩溃。你后续 `pip install pandas pymysql matplotlib` 再运行即可看到完整版本。

---

## 二、知识点讲解

### 1. Series：带标签的一维数组

Series 可以理解为"一列数据 + 一组索引"。它比 NumPy 一维数组多了**索引（index）**，所以取值时既能按下标，也能按标签。

```python
import pandas as pd

s = pd.Series([9.3, 8.8, 9.1], index=["甲", "乙", "丙"])
s.values     # array([9.3, 8.8, 9.1]) —— 底层值，类似 ndarray
s.index      # Index(['甲', '乙', '丙'])  —— 标签
s["乙"]      # 8.8，按标签取（注意不是位置）
s[1]         # 8.8，按位置取（整数索引时）
s.mean()     # 9.0666...，统计方法直接可用
```

**为什么要理解 Series**：DataFrame 的每一列都是一个 Series。你对某一列做的 `df["rating"].fillna(...)`，本质上就是在操作一个 Series。

### 2. DataFrame：二维表格

DataFrame 是"多个 Series 按列拼起来"的表格，有行索引 `index` 和列索引 `columns`。

```python
df = pd.DataFrame({
    "title": ["三体", "活着"],
    "rating": [9.3, 9.4],
})
df.shape        # (2, 2)：2 行 2 列
df.columns      # Index(['title', 'rating'])
df.dtypes       # 每一列的类型，清洗时必看
df.head()       # 前 5 行，快速预览
df["rating"]    # 取一列，返回 Series
df[["title", "rating"]]  # 取多列，返回 DataFrame（注意是列表包列名）
```

**常见坑**：`df["rating"]` 返回 Series，`df[["rating"]]` 返回只有一列的 DataFrame。写 `df[["rating"]].mean()` 也能跑，但结果类型是 Series；做一列运算时建议用前者。

### 3. loc 与 iloc：最核心的取值方式

这是今天的重点，用一句话记住：

- `df.loc[行标签, 列标签]` —— **按名字取**，标签是什么就写什么，切片是**闭区间**（包含右端点）。
- `df.iloc[行位置, 列位置]` —— **按编号取**，从 0 开始，切片是**左闭右开**（不含右端点）。

```python
df = pd.DataFrame(
    {"title": ["A", "B", "C"], "rating": [9.0, 8.5, 9.2]},
    index=["r1", "r2", "r3"],
)

df.loc["r1", "title"]        # 'A'，按标签取单个值
df.loc["r1":"r2", "title"]   # 前两行（含 r2！），这是 loc 的闭区间特性
df.iloc[0, 0]                # 'A'，第 0 行第 0 列
df.iloc[0:2, 0:1]            # 前两行、第 0 列，不含第 2 列

# 布尔索引：用条件数组筛选行，配合 loc 最常用
df.loc[df["rating"] >= 9.0, ["title", "rating"]]
```

**为什么容易错**：如果 DataFrame 的索引是默认的 `0,1,2...`，`loc[0:2]` 会取到 3 行（0、1、2），而 `iloc[0:2]` 只取 2 行（0、1）。今天脚本里会专门打印这个对比。

### 4. 缺失值：先找出来，再决定填还是删

Pandas 里缺失值通常显示为 `NaN`（数值）或 `None`（对象类型）。注意：**空字符串 `""` 不算缺失值**，必须先替换成 `NaN` 才能被识别。

```python
df.isna()                 # 每个位置的缺失标记，返回同形状布尔表
df.isna().sum()           # 每一列缺了多少个 —— 清洗第一步必做
df.notna()                # 与 isna 相反

df.dropna()               # 删除"任意一列有缺失"的行（太激进，慎用）
df.dropna(subset=["rating"])     # 只删 rating 缺失的行
df["rating"] = df["rating"].fillna(df["rating"].median())  # 中位数填充
df["category"] = df["category"].fillna(df["category"].mode()[0])  # 众数填充
```

**策略选择**：数值列用中位数（比均值抗异常值）；类别列用众数；缺失比例特别高（如 >50%）的整列可以考虑删除；只有在行本身信息不全且不影响分析时才 `dropna`。

### 5. 重复值：先定义"重复"再去重

```python
df.duplicated()                    # 整行完全一样才算重复
df.duplicated(subset=["book_id"])  # 业务上更常用：主键重复就算重复
df.duplicated(subset=["book_id"], keep="last")  # 保留最后一条

df.drop_duplicates(subset=["book_id"], keep="first")
```

**为什么要指定 subset**：同一本书两次录入时评分可能略有差别，整行比较会漏掉；用业务主键 `book_id` 判断才是正确口径。今天的 CSV 里就故意放了 3 条重复 `book_id`。

### 6. 类型转换：让脏字符串变成可计算的数值

从 CSV 读进来的列默认是字符串，`"9.3"` 看起来像数字，其实不能参与计算。三种常用武器：

```python
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")   # 转不了的变成 NaN
df["counts"] = pd.to_numeric(
    df["counts"].str.replace(",", "", regex=False), errors="coerce"
)                                                              # 先去千分位再转
df["price"] = pd.to_numeric(
    df["price"].str.replace("元", "", regex=False), errors="coerce"
)
df["pub_year"] = df["pub_year"].astype(int)   # 确认无缺失、无小数后才能强转
```

`errors="coerce"` 是关键词：它把 `"未知"`、`"abc"` 这类无法转换的值** quietly 变成 NaN**，而不是让整个程序崩掉。这正是 `to_numeric` 比 `astype(float)` 更适合脏数据的原因。

> `regex=False` 在 Python 3.7 环境下可避免正则警告与歧义，字符串替换更可预期。

---

## 三、LeetCode 每日一题（Day29）

### 题目：14. 最长公共前缀（简单）

> 编写一个函数来查找字符串数组中的最长公共前缀。
>
> 如果不存在公共前缀，返回空字符串 `""`。
>
> 示例 1：输入 `["flower","flow","flight"]`，输出 `"fl"`。
>
> 示例 2：输入 `["dog","racecar","car"]`，输出 `""`。
>
> 说明：所有输入只包含小写字母 a–z。

### 思路讲解

两种常见写法，今天用**横向扫描**，最直观：

1. 先取第一个字符串 `strs[0]` 当作"当前公共前缀" `prefix`。
2. 依次和后面的字符串比较：只要 `prefix` 不是下一个字符串的前缀，就把 `prefix` 最后一个字符砍掉，再比一次。
3. 全部字符串都比完，`prefix` 就是答案；中途变成空串可以直接返回。

判断"是不是前缀"用 `s.startswith(prefix)`，strcmp 的活交给标准库，代码短且不易错。

时间复杂度：设最短字符串长度为 m、字符串个数为 n，最坏 O(m·n)；空间复杂度 O(m)（只存前缀）。

### Python 代码（LeetCode 提交版）

```python
from typing import List

class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        if not strs:                     # 边界：空列表直接返回空串
            return ""
        prefix = strs[0]                 # 以第一个字符串为初始前缀
        for s in strs[1:]:               # 从第二个开始逐个对比
            while not s.startswith(prefix):  # 只要不是前缀就缩短一格
                prefix = prefix[:-1]
                if not prefix:           # 缩短到空说明没有公共前缀
                    return ""
        return prefix
```

**和今天知识点的联系**：这题在练"逐个元素扫描 + 边界处理"，和 Pandas 清洗的思路很像——先确定一个基准（第一个字符串 / 中位数），再逐列处理异常。另外 `"flower".startswith("fl")` 这类字符串方法，正是今天处理 `" 8.8 "`、`"1,234"` 这类脏值时的常用工具。

---

## 四、今日文件清单

| 文件 | 作用 |
|---|---|
| `day29_data.csv` | 本计划自建的 24 行图书数据，含空值、重复 id、脏字符串、超范围值 |
| `day29_pandas_basics.py` | 主实战脚本：Series / DataFrame / loc / iloc / 缺失值 / 重复值 / 类型转换 + 闭环 |
| `day29_schema.sql` | 清洗后图书表的建表语句（MySQL 入库用，带中文讲解注释） |
| `day29_练习.md` | 随堂配套习题，覆盖每个知识点，含参考答案与解析 |
| `day29_homework.md` | 课后综合作业（综合闭环与迁移） |
| `day29_计划说明.md` | 本文件 |

脚本运行时还会（若不存在则）生成：

| 文件 | 作用 |
|---|---|
| `day29_clean.csv` | 脚本输出的干净数据集 |
| `day29_report.md` | 脚本输出的简版分析报告 |
| `day29_rating_bar.png` | 装有 matplotlib 时输出评分柱状图 |

> **不覆盖说明**：本次为 Day29 全新目录，创建前已检查，未发现任何同名文件，因此**无文件被跳过**。脚本内部对 `day29_clean.csv`、`day29_report.md`、`day29_rating_bar.png` 也做了"存在则跳过写入"的保护，重复运行不会覆盖已有产物。
