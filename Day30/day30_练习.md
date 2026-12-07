# Day30 随堂配套练习（Pandas 进阶）

> 覆盖知识点：merge、groupby、pivot_table / crosstab、cut / qcut 分箱、apply。
> 每题附参考答案与解析。建议先自己做再对答案。与 `day30_homework.md`（综合作业）分工不同。

---

## 一、merge 表连接

### 1.（选择）`pd.merge(a, b, on='id', how='left')` 的结果中，左表某行的 id 在右表中不存在，该行的右表列会被填成什么？

A. 报错　B. 0　C. NaN　D. 空字符串

**答案：C**
**解析：** left 连接以左表为准，右表无匹配时对应列填 NaN，与 SQL 的 LEFT JOIN 行为一致。这也就是"孤儿记录"在 Pandas 里的表现形式。

### 2.（判断）`pd.merge` 的连接键 `on` 要求两表都必须有这一列；若两表列名不同，则需用 `left_on` 和 `right_on` 分别指定。（　）

**答案：正确**
**解析：** `on` 只接受两表共有的列名；列名不一致时用 `left_on='a表的列', right_on='b表的列'`，例如图书表的 `pid` 连出版社表的 `publisher_id`。

### 3.（填空）图书表 30 行，出版社表 5 行，按 `publisher_id` 做 merge。若出版社表中某个 id 出现了 2 次（重复行），merge 后的总行数将 ______（"等于/大于/小于"30）。

**答案：大于 30**
**解析：** 连接键在右表重复会造成一对多"行膨胀"：左表每条匹配该 id 的记录都会被复制成 2 行。这是 merge 最常见的坑，合并前应先检查键列唯一性（如 `pubs['publisher_id'].is_unique`）。

### 4.（代码改错）下面的代码想按 publisher_id 连接两张表，找出错误并改正：

```python
result = pd.merge(books, pubs, on='pub_id', how='inner', suffixes='')
```

**参考答案：**
```python
result = pd.merge(books, pubs, on='publisher_id', how='inner', suffixes=('_books', '_pubs'))
```
**解析：** ① `on='pub_id'`：若两表没有这一列会报 KeyError，两表共有列是 `publisher_id`；② `suffixes` 的值必须是字符串元组/列表（如 `('_x','_y')`），不能传空字符串，否则同名列冲突时无法区分。

---

## 二、groupby 分组聚合

### 5.（选择）`df.groupby(['category', 'pub_year'])['rating'].mean()` 的结果是什么形式？

A. 普通单层索引的 Series　B. 带多层索引的 Series　C. DataFrame 且分组列是普通列　D. list

**答案：B**
**解析：** 多键分组结果带 MultiIndex（category 与 pub_year 两层索引）。要变回普通列需要 `.reset_index()`，这是把分组结果入库/画图前的标准动作。

### 6.（填空）groupby 的工作机制被称为 ______ - ______ - ______。

**答案：split - apply - combine**
**解析：** 切分（Split）→ 应用（Apply，每组算统计量）→ 合并（Combine）。没有 pandas 时用 dict + 循环也能手动实现这三步，建议亲手写一次加深理解。

### 7.（选择）以下哪种写法能一次算出"每组平均评分"和"每组图书数"两列？

A. `df.groupby('publisher_name').agg({'rating': 'mean', 'book_id': 'count'})`
B. `df.groupby('publisher_name').mean()`
C. `df.groupby('publisher_name').agg('mean', 'count')`
D. `df.groupby('publisher_name')['rating'].mean()`

**答案：A**
**解析：** `.agg()` 传字典可以"不同列用不同函数"，rating 用 mean、book_id 用 count。B 只有 mean 一列；C 把多个函数同时用到所有数值列，结果是多层列，不是想要的形态；D 只有一列。

### 8.（判断）分组键那一列含 NaN 时，这些行默认会被包含在统计中。（　）

**答案：错误**
**解析：** groupby 默认 `dropna=True`，分组键为 NaN 的行会被直接跳过。若想保留 NaN 组需显式写 `groupby(..., dropna=False)`（pandas 1.1+ 支持）。

### 9.（实操）基于图书表 `books`，写出：按类别 `category` 统计平均价格与最高评分，结果列名为"均价""最高分"，并拍平索引。

**参考答案：**
```python
result = (books.groupby('category')
                .agg(均价=('price', 'mean'), 最高分=('rating', 'max'))
                .reset_index())
```
**解析：** 命名聚合的写法是 `新列名=('原列', '函数')`，可读性比字典写法好；`reset_index()` 把 category 从索引变回普通列。若 rating 有 NaN，max 会自动忽略 NaN。

---

## 三、pivot_table 与 crosstab

### 10.（选择）`pd.pivot_table` 的 `aggfunc` 参数不指定时，默认是什么？

A. count　B. sum　C. mean　D. first

**答案：C**
**解析：** Pandas 透视表默认 aggfunc='mean'，注意与 Excel 透视表默认"计数"不同——这是高频易错点。

### 11.（填空）`pd.crosstab(df['publisher_name'], df['category'])` 默认统计的是单元格的 ______；若想统计均分，需要加参数 `values=______ , aggfunc=______`。

**答案：频数（计数）；values='rating', aggfunc='mean'**
**解析：** crosstab 本质是计数版透视表；要换成统计均分需同时指定 values（被统计的列）和 aggfunc（统计方式）。

### 12.（简答）pivot_table 和 groupby 各适合什么场景？举一个今天的例子。

**参考答案：** groupby 是"长表思维"，适合产出明细式的分组统计表（如"出版社+年份 → 均分/图书数"，直接入库）；pivot_table 是"宽表呈现"，把一个维度铺成列，适合**横向对比**（如行=年份、列=类别，一眼看某年哪类书评分高）。今天维度二用 pivot_table 看评分随年份、类别的变化，维度一用 groupby 产出可入库的长表。

### 13.（实操）用 pivot_table 实现：行=pub_year，列=category，值=rating_count 总量（注意是求和），缺失处填 0，并加行列合计。

**参考答案：**
```python
pt = pd.pivot_table(df, index='pub_year', columns='category',
                    values='rating_count', aggfunc='sum',
                    fill_value=0, margins=True)
```
**解析：** 三个关键参数：`aggfunc='sum'`（换掉默认 mean）、`fill_value=0`（某年某类没书时显示 0 而不是 NaN）、`margins=True`（追加 All 行/列，即合计）。

---

## 四、cut / qcut 分箱

### 14.（填空）`pd.cut(x, bins=[7.0, 8.0, 9.0], labels=['低', '高'])` 的区间是左 ______ 右 ______（填"开"或"闭"）。

**答案：左开右闭**
**解析：** 默认 (7.0, 8.0]、(8.0, 9.0]。评分恰好等于 7.0 的样本会落到边界外变成 NaN——所以自建数据里最小评分要设计在最小边界之上，或用 `right=False` 改为左闭右开。

### 15.（选择）价格分布严重右偏（大部分书 30~80 元，少数 128 元），想让每档书数量大致相等，应使用？

A. pd.cut 等宽分箱　B. pd.qcut 分位数分箱　C. pd.value_counts　D. pd.merge

**答案：B**
**解析：** qcut 按分位数切箱，每箱样本数接近相等；cut 是人为/等宽切箱，右偏数据会导致低价档挤一堆、高价档没几本。

### 16.（判断）`pd.cut` 分箱结果的数据类型是 float。（　）

**答案：错误**
**解析：** cut/qcut 返回 Categorical（分类）类型，每个值是一个带标签的类别，可以直接 `value_counts()`、`groupby()`，这正是分箱的意义——把连续变量转成"档位"。

### 17.（实操）评分列 rating（已填充缺失，范围 7.0~10），按 [7.0, 8.0, 8.5, 9.0, 10.0] 分成四档并统计各档数量。

**参考答案：**
```python
bins = [7.0, 8.0, 8.5, 9.0, 10.0]
labels = ['普通', '良好', '优秀', '神作']
df['rating_level'] = pd.cut(df['rating'], bins=bins, labels=labels)
print(df['rating_level'].value_counts().sort_index())
```
**解析：** labels 数量 = bins 数量 - 1；value_counts 输出各档频数，sort_index 按档位顺序排列（Categorical 会按定义顺序而非字母序）。

---

## 五、apply 自定义逻辑

### 18.（选择）`df.apply(func, axis=1)` 中，func 收到的参数是什么？

A. 一个单元格的值　B. 一列（Series）　C. 一行（Series），可用 `row['列名']` 取值　D. 整个 DataFrame

**答案：C**
**解析：** axis=1 表示"沿行方向应用"，每次传入一行 Series；axis=0（默认）传一列。按行取字段用 `row['price']` 而不是 `row.price`（列名含中文/特殊字符时点访问会失效）。

### 19.（代码改错）下面的代码想给每本书标注价格等级，找出所有问题：

```python
df['price_tag'] = df.apply(lambda p: '贵' if p > 80 else '便宜', axis=1)
```

**参考答案：**
```python
df['price_tag'] = df['price'].apply(lambda p: '贵' if p > 80 else '便宜')
# 或按行写：
df['price_tag'] = df.apply(lambda row: '贵' if row['price'] > 80 else '便宜', axis=1)
```
**解析：** axis=1 时 lambda 收到的是**整行**而不是价格数值，`p > 80` 在拿一行和数字比较必然出错。要么先选列再 apply（收到标量），要么在 lambda 里用 `row['price']`。

### 20.（简答）"能用向量化就别用 apply"——举出两个可以替代 apply 的向量化写法。

**参考答案：** ① `df['title_len'] = df['title'].str.len()`（字符串列的 .str 系列方法，替代 `apply(len)`）；② `df['is_expensive'] = df['price'] > 80` 或 `np.where(df['price'] > 80, '贵', '便宜')`（布尔条件/np.where，替代 if-else 型 lambda）。apply 是最后的兜底：只有内置方法确实表达不了的自定义逻辑才用它，因为它是逐元素 Python 循环，数据量大时最慢。

---

## 自测打卡

全部做完后，试着不看资料回答：**merge 的 how 四种模式分别对标 SQL 什么 JOIN？groupby 后想变成普通列要调什么方法？pivot_table 默认聚合函数是什么？cut 和 qcut 的区别一句话怎么说？** 答得上来，今天就过关。
