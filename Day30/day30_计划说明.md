# Day30 计划说明：Pandas 进阶（groupby / 透视表与交叉表 / merge / 分箱 / apply）

> 生成日期：2026-11-30 ｜ 模块：Pandas 进阶 ｜ 闭环任务：出版社 + 年份分组、评分-年份透视、评分区间分箱，输出 3 个维度结果

---

## 一、今天学什么，为什么重要

Day29 你已经会用 Pandas 做「单表清洗」了。但真实分析里，90% 的问题都是**分组聚合问题**：
「每个出版社的平均分是多少？」「评分随年份怎么变？」「高分书集中在哪个价格段？」

今天 5 个知识点就是回答这些问题的标准武器，它们构成一条完整链路：

```
merge（把两张表拼起来）
   ↓
groupby（按维度分组算统计量）   ←——— 数据分析的核心中的核心
   ↓
pivot_table / crosstab（把结果摆成更直观的"表里看"形式）
   ↓
cut / qcut（把连续值切成区间，比如评分分档）
   ↓
apply（自定义逻辑，兜底一切内置方法干不了的活）
```

---

## 二、知识点逐个讲透

### 2.1 merge：表连接（对标 MySQL JOIN）

`pd.merge(左表, 右表, on='键', how='连接方式')`，逻辑和 MySQL 的 JOIN 一模一样：

| how | 对标 SQL | 效果 |
|---|---|---|
| `inner`（默认） | INNER JOIN | 两表键都存在的行 |
| `left` | LEFT JOIN | 以左表为准，右表没匹配到的填 NaN |
| `right` | RIGHT JOIN | 以右表为准 |
| `outer` | FULL JOIN | 全部保留，缺的填 NaN |

要点：
- `on` 是两表同名列；两表列名不同用 `left_on` / `right_on`。
- 如果连接键在右表有重复（比如一个出版社对应多本书），行数会**膨胀**，这是最容易踩的坑。
- `suffixes=('_x', '_y')` 控制同名列冲突时的后缀。
- 另外 `df.join()` 按索引拼接、`pd.concat()` 上下/左右堆叠，merge 是按「列值」拼接，别混淆。

### 2.2 groupby：分组聚合（split-apply-combine）

```python
df.groupby('category')['rating'].mean()                 # 单键
df.groupby(['publisher_name', 'pub_year'])['rating'].agg(['mean', 'count'])
```

心智模型是三步：
1. **Split**：按键把 DataFrame 切成若干组；
2. **Apply**：对每组应用同一个函数（mean / sum / count / max / 自定义函数）；
3. **Combine**：把各组结果拼回一张表。

要点：
- 双键分组得到**多层索引**（MultiIndex），加 `.reset_index()` 变回普通列，方便后续处理和入库。
- `.agg()` 可以一次传多个统计量、还可以对不同列用不同函数：
  `df.groupby('category').agg(均分=('rating','mean'), 本数=('book_id','count'))`（命名聚合，可读性好）。
- `.transform()` 返回「和原表等长」的结果（如组内均值广播回去），与 `apply` 的区别要分清。
- 隐含考点：分组列中有 NaN 时，**该行默认被跳过**。

### 2.3 pivot_table 与 crosstab：透视表与交叉表

```python
pd.pivot_table(df, index='pub_year', columns='category',
               values='rating', aggfunc='mean', fill_value=0, margins=True)
pd.crosstab(df['publisher_name'], df['category'])       # 默认计数
```

- `pivot_table`：行=一个维度，列=另一个维度，单元格=某个统计量。`aggfunc` **默认是 mean**（和 Excel 透视表的默认"计数"不同，别记错）。`margins=True` 加行列合计。
- `crosstab`：pivot_table 的计数特例（`aggfunc='count'` 且 values 不指定时的便捷写法），适合看「类别 × 类别」的频数分布。
- 记忆：groupby 是「长表思维」，pivot_table 是「宽表呈现」，两者可以互相推导。

### 2.4 cut / qcut：分箱

```python
pd.cut(df['rating'], bins=[7.0, 8.0, 8.5, 9.0, 10],
       labels=['普通', '良好', '优秀', '神作'])           # 等宽自定义区间
pd.qcut(df['price'], q=5, labels=['低','偏低','中','偏高','高'])  # 按分位数切
```

- `cut`：**人为指定边界**（等宽或不等宽），业务含义清楚，比如评分分档。
- `qcut`：**按分位数切**，保证每箱样本数大致相等，适合长尾数据（如价格）。
- 结果是 Categorical 类型，可直接 `value_counts()`、`groupby`。
- 坑：`bins` 是「左开右闭」`(a, b]`，想左闭右开传 `right=False`；低于最小边界的值会变 NaN。

### 2.5 apply：自定义逻辑兜底

```python
df['title_len'] = df['title'].apply(len)
df['price_level'] = df['price'].apply(lambda p: '贵' if p > 80 else ('中等' if p > 50 else '便宜'))
```

- `apply` 把一个函数作用到**每一行/每一列**（`axis=0` 按列、`axis=1` 按行）。
- 原则：能用内置向量化方法（`map`、`np.where`、字符串 `.str.`）就别用 apply，**apply 是最后的兜底**，性能最差但最灵活。
- axis=1 时函数收到的是「一行」（Series），取值用 `row['列名']`。

---

## 三、闭环实战任务（今天的代码做什么）

数据源全部**自建**（不依赖任何旧数据文件）：

| 文件 | 内容 |
|---|---|
| `day30_publishers.csv` | 5 家出版社（id、名称、城市） |
| `day30_books.csv` | 30 本图书（含 2 条评分缺失），出版社 id 关联上面那张表 |

`day30_pandas_advanced.py` 按以下流程跑通闭环：

1. **merge**：图书表 inner 连接出版社表（并演示 left 连接的差异）；
2. **groupby**：出版社 + 年份双键分组 → 平均评分、图书数（维度一）；
3. **pivot_table**：评分-年份-类别透视（维度二）；
4. **crosstab**：出版社 × 类别频数交叉表；
5. **cut / qcut**：评分四档分箱 + 价格五分位分箱；
6. **apply**：书名长度列 + 价格等级列；
7. 三个维度的结果汇总写入 `day30_report.md`（若已存在则不覆盖）。

没装 pandas 时自动降级：用标准库 csv + defaultdict 演示 groupby 核心思想，不会崩溃。

---

## 四、每日固定动作：LeetCode

**第 88 题：合并两个有序数组（简单）** —— 和今天 merge 的主题呼应：两个数据源合并成一个。

### 题目

给你两个按**非递减顺序**排列的整数数组 `nums1` 和 `nums2`，以及两个整数 `m` 和 `n`，分别表示 `nums1` 和 `nums2` 中的元素数目。
请你**合并** `nums2` 到 `nums1` 中，使合并后的数组同样按非递减顺序排列。
注意：最终合并结果不应由函数返回，而是存储在数组 `nums1` 中——`nums1` 的初始长度为 m + n，其中前 m 个元素表示应合并的元素，后 n 个元素为 0，应忽略。`nums2` 长度为 n。

示例：
```
输入：nums1 = [1,2,3,0,0,0], m = 3, nums2 = [2,5,6], n = 3
输出：[1,2,2,3,5,6]
```

### 思路讲解

**最容易想到的**：把 nums2 拷进 nums1 尾部再排序，O((m+n)log(m+n))，能过但浪费了「两数组已有序」这一条件。

**最优解：逆向双指针（从后往前填）**：
- 两个数组各自有序，合并结果最大值一定来自两个数组的"当前末尾"中较大者。
- 如果从前往后填，nums1 前段的有效数据会被覆盖；**从后往前**填就没有这个问题。
- 用指针 `i` 指向 nums1 有效段末尾（m-1），`j` 指向 nums2 末尾（n-1），`k` 指向 nums1 真正末尾（m+n-1）。
- 每次取 `nums1[i]` 与 `nums2[j]` 中**较大**的放到 `k` 位置，对应指针左移。
- 循环条件：`j >= 0` 时继续——如果 nums2 先用完，nums1 前段本来就在正确位置，不用动。

时间 O(m+n)，空间 O(1)。

### Python 代码

```python
def merge(nums1, m, nums2, n):
    # i 指向 nums1 有效数据的末尾，j 指向 nums2 的末尾，k 指向 nums1 的物理末尾
    i, j, k = m - 1, n - 1, m + n - 1
    # 只要 nums2 还有元素没归位，就继续填（nums2 用完后 nums1 前段天然有序，无需处理）
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            # nums1 当前的元素更大，放到 k 位置，i 左移
            nums1[k] = nums1[i]
            i -= 1
        else:
            # nums2 的元素更大（或 nums1 已用完），放 nums2 的元素，j 左移
            nums1[k] = nums2[j]
            j -= 1
        # 每填好一个位置，k 左移
        k -= 1
    return nums1


if __name__ == '__main__':
    nums1 = [1, 2, 3, 0, 0, 0]   # LeetCode 示例输入
    nums2 = [2, 5, 6]
    print(merge(nums1, 3, nums2, 3))   # 期望输出 [1, 2, 2, 3, 5, 6]
```

建议手写一遍再跑，15 分钟内完成。

---

## 五、今日文件清单

| 文件 | 说明 |
|---|---|
| `day30_计划说明.md` | 本文件（知识点讲解 + LeetCode 88） |
| `day30_publishers.csv` | 自建数据源：出版社表（5 行） |
| `day30_books.csv` | 自建数据源：图书表（30 行，含缺失评分） |
| `day30_pandas_advanced.py` | 闭环实战代码（头部带知识点讲解注释） |
| `day30_练习.md` | 随堂配套习题（覆盖全部知识点，含答案解析） |
| `day30_homework.md` | 课后综合作业 |
| `day30_report.md` | 运行脚本后自动生成的结果报告 |

> 注：今日无同名文件冲突，所有文件均为新建。
