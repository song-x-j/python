# Day29 配套练习：Pandas 基础（Series / DataFrame / loc / iloc / 缺失值 / 重复值 / 类型转换）

> 针对今天**每个知识点**的随堂练习，题型含选择 / 填空 / 判断 / 简答 / 代码改错 / 实操。
> 与 `day29_homework.md`（课后综合作业）分工不同：这里重**单项概念与技能点**，作业重**综合闭环与迁移**。
> 数据一律用本计划自建的 `day29_data.csv`（24 行图书数据，含 3 条重复 book_id 和多种脏字符串）。
> 建议先自己做，再看文末参考答案与解析。

---

## 一、选择题（单选）

**1.** 关于 Series，下列说法**错误**的是？
- A. 它是一维带标签的数组
- B. DataFrame 的每一列都是一个 Series
- C. 它只能存数值，不能存字符串
- D. `s.index` 可以查看它的标签索引

**2.** 执行 `df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})` 后，`df.shape` 的结果是？
- A. `(2, 2)`
- B. `(2,)`
- C. `(4,)`
- D. `(1, 2)`

**3.** 有 `df = pd.DataFrame({"t": ["A","B","C"]}, index=["r1","r2","r3"])`，能取到第 1 行（标签 r1）的列 t 的正确写法是？
- A. `df.iloc["r1", "t"]`
- B. `df.loc["r1", "t"]`
- C. `df.loc[0, "t"]`
- D. `df["r1"]["t"]`

**4.** 默认数字索引（0,1,2,...）下，`df.loc[0:2]` 与 `df.iloc[0:2]` 的行数分别是？
- A. 都是 2 行
- B. 都是 3 行
- C. 3 行、2 行
- D. 2 行、3 行

**5.** `df["rating"]` 与 `df[["rating"]]` 的区别是？
- A. 完全一样
- B. 前者返回 Series，后者返回只有一列的 DataFrame
- C. 前者返回 DataFrame，后者返回 Series
- D. 前者会报错

**6.** 关于缺失值，下列说法正确的是？
- A. 空字符串 `""` 会被 `isna()` 自动识别为缺失
- B. `"未知"` 会被 pandas 默认当成缺失值
- C. `df.isna().sum()` 可以统计每列缺失数量
- D. `df.dropna()` 只删除 rating 列缺失的行

**7.** 业务上要按图书主键去重，最合适的写法是？
- A. `df.drop_duplicates()`
- B. `df.drop_duplicates(subset=["book_id"], keep="first")`
- C. `df.dropna(subset=["book_id"])`
- D. `df["book_id"].unique()`

**8.** `pd.to_numeric(s, errors="coerce")` 的作用是？
- A. 转换失败时抛出 ValueError
- B. 转换失败时把该值变成 NaN
- C. 把所有值强制转成整数
- D. 自动去掉字符串里的逗号

**9.** 要把 `"1,234"` 转成数值 1234，正确的步骤是？
- A. 直接 `astype(int)`
- B. `pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce")`
- C. `s.replace(",", "")` 后直接相加
- D. `s.strip()` 后 `astype(float)`

---

## 二、填空题

**1.** Series 的两个核心属性是 `s.values`（底层值）和 `s.______`（标签索引）。

**2.** 取 DataFrame 的多列要写成 `df[[列名1, 列名2]]`，外层是______，这点和只取一列不同。

**3.** `df.loc[行标签, ______]`；`df.iloc[行位置, ______]`。

**4.** `loc` 的切片是______区间（含右端点），`iloc` 的切片是左闭右开区间。

**5.** 检查每列缺失数量的常用写法是 `df.______().sum()`。

**6.** 数值列的缺失值通常用它自己的______填充（比均值更抗异常值）；类别列常用______填充。

**7.** 查重时若认为"book_id 相同即重复"，应写 `df.duplicated(subset=[______])`。

**8.** 把 `"35.00元"` 变成 35.0，需要先用 `.str.replace("元", "", regex=False)` 去掉单位，再用 `pd.______` 转换。

---

## 三、判断题

**1.** `df.iloc[0, 1]` 表示取第 0 行第 1 列，下标从 0 开始。（ ）

**2.** `df.loc[0:2]` 一定取 2 行。（ ）

**3.** 空字符串 `""` 和 `NaN` 在 pandas 里是同一个东西。（ ）

**4.** `df.dropna(subset=["rating"])` 只会删除 rating 缺失的行，其他列缺失不受影响。（ ）

**5.** `drop_duplicates()` 默认按整行比较，所以两条 book_id 相同但评分不同的记录不会被去掉。（ ）

**6.** `errors="coerce"` 会把无法转换的值变成缺失值，而不是让程序崩溃。（ ）

---

## 四、简答题

**1.** 用自己的话说明 Series 和 DataFrame 的关系，并解释为什么 `df["rating"]` 与 `df[["rating"]]` 返回的类型不同。

**2.** 为什么说 "`loc` 按名字、`iloc` 按位置"？请结合默认数字索引下 `loc[0:2]` 与 `iloc[0:2]` 的差异说明这个坑。

**3.** 今天的数据里 `rating` 列出现了 `""`、`"未知"`、`12.5` 三种问题值。请分别说明它们属于什么类型的问题，以及你对每一步采取的处理策略与理由。

---

## 五、代码改错题（指出错误并给出改正）

**1.** 下面代码想把 rating 列清洗成可计算的数值，请找出至少 **2 处错误**并改正：

```python
import pandas as pd
df = pd.read_csv("day29_data.csv", dtype=str)
df["rating"] = df["rating"].astype(float)        # ①
df.loc[df["rating"] > 10, "rating"] = ""          # ②
df["rating"] = df["rating"].fillna(df["rating"].mean())  # ③
```

**2.** 下面代码想"取前 2 行的 title 与 rating 两列"，请指出错误并改正：

```python
part1 = df.iloc[0:2, "title":"rating"]   # ①
part2 = df.loc[df["rating"] >= 9, 0:2]   # ②
```

---

## 六、实操题

> 以下题目都基于 `Day29/day29_data.csv`。没装 pandas 时可以先看思路，装了以后运行验证。

**1.** 读取数据后，打印：总行数、每列缺失数量（`""`、`"未知"` 要先替换成缺失）、按 `book_id` 判断的重复行数。要求写出替换脏标记的那一行代码。

**2.** 把 `rating`、`counts`、`price` 三列转成数值，其中 `counts` 要先去掉千分位逗号、`price` 要先去掉"元"字。然后把评分超过 10 的值置为缺失，并用中位数填充。打印填充值是多少。

**3.** 分别用 `loc` 和 `iloc` 完成：
   - 用 `loc` 取出评分 >= 9.2 的 `title` 和 `rating`；
   - 用 `iloc` 取前 3 行的第 1、2 列（位置索引）。

**4.** 在清洗后的数据上，按 `book_id` 去重，然后新增一列 `rating_level`：评分 >= 9 为"优秀"，< 8.5 为"待提升"，其余为"中等"。要求用 `df.loc[条件, 列]` 的方式赋值，**不要写 for 循环**。

---

## 参考答案与解析

### 一、选择题

1. **C**。Series 可以存字符串、数值、布尔等任意类型（同一列内类型可不同），只是底层是 NumPy 数组时通常 homogeneous；说"只能存数值"错误。A/B/D 都是正确描述。
2. **A**。`shape` 按（行数, 列数）返回，2 行 2 列。
3. **B**。`loc` 用标签取，行标签是 `"r1"`、列名是 `"t"`。`iloc` 只接受整数位置；`loc[0, ...]` 在字符串索引下会按标签找 0，找不到。
4. **C**。`loc` 切片含右端点，取 0、1、2 共 3 行；`iloc` 左闭右开，取 0、1 共 2 行。
5. **B**。单列名用字符串返回 Series；传入列表（即使只有一个名字）返回 DataFrame。
6. **C**。`isna()` 不认 `""` 和 `"未知"`，必须先替换；`dropna()` 默认删除任意列缺失的行，不是只删 rating。
7. **B**。指定 `subset` 按业务主键判断；`unique()` 只是查看不重复值，不会删除行。
8. **B**。`errors="coerce"` 让坏值安静地变成 NaN，这是脏数据场景的首选。它不会自动去逗号（那是 `str.replace` 的活）。
9. **B**。先用 `.str.replace(",", "", regex=False)` 去逗号，再用 `to_numeric` 转换；`astype(int)` 遇到逗号会直接报错。

### 二、填空题

1. `index`
2. 列表（中括号 `[]`）
3. 列标签；列位置
4. 闭
5. `isna`（或 `isnull`）
6. 中位数；众数
7. `"book_id"`
8. `to_numeric`

### 三、判断题

1. **对**。`iloc` 按位置，从 0 开始。
2. **错**。默认数字索引下 `loc[0:2]` 含右端点，取 3 行。
3. **错**。`""` 是普通空字符串，`isna()` 返回 False；必须先替换成 `None`/`NaN`。
4. **对**。`subset` 限定参与判断的列。
5. **对**。默认整行比较，评分不同就被当成两行；所以业务上去重必须指定 `subset=["book_id"]`。
6. **对**。这正是 `coerce` 的设计目的。

### 四、简答题（要点）

1. **参考要点**：Series 是一维带标签数组，DataFrame 是二维表格，每列是一个 Series。`df["rating"]` 用单个列名字符串索引，返回该列本身（Series）；`df[["rating"]]` 传的是"列名列表"，pandas 解释为"取一个子表"，所以返回 DataFrame，哪怕子表只有一列。
2. **参考要点**：`loc` 的索引参数是标签（label），`iloc` 的参数是整数位置（position）。默认索引恰好是 0,1,2... 时容易误以为两者一样，但 `loc` 切片是闭区间，`loc[0:2]` 取 3 行；`iloc` 左闭右开，`iloc[0:2]` 取 2 行。自定义字符串索引后差异更明显。
3. **参考要点**：`""` 是"看起来空但不是缺失"的字符串，需替换为缺失；`"未知"` 是文字占位符，同样替换；`12.5` 是超出 0–10 合理范围的异常值，先置为缺失再统一填充。填充用中位数（9.1）而不是均值，因为中位数对异常值不敏感；按 `book_id` 去重要在填充前做，避免重复记录影响众数/中位数统计口径。

### 五、代码改错题（解析）

**1. 错误与改正**

- **错误①**：`astype(float)` 遇到 `"未知"` 会抛 `ValueError`，程序崩溃。应改为 `pd.to_numeric(df["rating"], errors="coerce")`。
- **错误②**：把非法值设成空字符串 `""`，又混回了字符串类型，后面 `fillna` 不认识它。应设为 `None`/`NaN`。
- **错误③（改进点）**：用均值填充不如用中位数稳健；今天数据里有 12.5 这种超范围值，中位数更合适。

```python
import pandas as pd
df = pd.read_csv("day29_data.csv", dtype=str, keep_default_na=False)
df["rating"] = df["rating"].astype(str).str.strip()
df["rating"] = df["rating"].replace(["", "未知", "unknown"], None)
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df.loc[df["rating"] > 10, "rating"] = None
df["rating"] = df["rating"].fillna(df["rating"].median())  # 中位数填充
```

**2. 错误与改正**

- `iloc` 只能用整数位置或整数切片，`"title":"rating"` 是标签切片，会报错。要用 `df.loc[0:2, "title":"rating"]`（注意含第 2 行），或 `df.iloc[0:2, 0:2]`。
- `loc` 的列选择也必须写标签，`0:2` 会被当成标签 0 到 2（列名不是数字时找不到）。应写成 `df.loc[df["rating"] >= 9, ["title", "rating"]]`。

```python
part1 = df.iloc[0:2, 0:2]                         # 按位置：前 2 行、前 2 列
part2 = df.loc[df["rating"] >= 9, ["title", "rating"]]  # 按标签 + 布尔条件
```

### 六、实操题（参考代码）

**1.**

```python
import pandas as pd
df = pd.read_csv("day29_data.csv", dtype=str, keep_default_na=False)
print("原始行数：", len(df))
df = df.replace(["", "未知", "unknown", "NULL"], None)
print(df.isna().sum().to_string())
print("book_id 重复行数：", df.duplicated(subset=["book_id"]).sum())
```
要点：脏标记必须先归一为缺失，`isna()` 才统计得到。

**2.**

```python
df["counts"] = pd.to_numeric(
    df["counts"].str.replace(",", "", regex=False), errors="coerce"
)
df["price"] = pd.to_numeric(
    df["price"].str.replace("元", "", regex=False).str.strip(), errors="coerce"
)
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df.loc[df["rating"] > 10, "rating"] = None
med = df["rating"].median()
df["rating"] = df["rating"].fillna(med)
print("填充中位数：", med)
```
要点：合法评分的中位数约为 **9.1**（超范围的 12.5、空值、"未知"都被排除后取中位数）。

**3.**

```python
# loc：按标签 + 布尔条件筛选
print(df.loc[df["rating"] >= 9.2, ["title", "rating"]])

# iloc：按位置取前 3 行、第 1~2 列（左闭右开）
print(df.iloc[0:3, 0:2])
```
要点：`loc` 里列写列名列表，`iloc` 里列写整数位置。

**4.**

```python
df = df.drop_duplicates(subset=["book_id"], keep="first").reset_index(drop=True)
df["rating_level"] = "中等"
df.loc[df["rating"] >= 9.0, "rating_level"] = "优秀"
df.loc[df["rating"] < 8.5, "rating_level"] = "待提升"
print(df["rating_level"].value_counts())
```
要点：先去重再打标签，避免重复行影响统计；`loc` 条件赋值一步到位，无需 for 循环。
