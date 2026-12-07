# -*- coding: utf-8 -*-
"""
================================================================================
Day30 闭环实战：Pandas 进阶 —— groupby / 透视表与交叉表 / merge / 分箱 / apply
================================================================================

【本文件开头先上一段"教材式"讲解，打开就能复习当天知识点】

一、merge：表连接
------------------------------------------------------------------------
pd.merge(左表, 右表, on='连接键', how='连接方式')
- 对标 MySQL 的 JOIN：inner（默认，取交集）、left（左表全保留）、right、outer。
- 连接键在右表有重复时行数会膨胀（一对多连接），这是最常见的坑。
- 同名列冲突时自动加 _x / _y 后缀，可用 suffixes 参数自定义。

二、groupby：分组聚合（split-apply-combine）
------------------------------------------------------------------------
df.groupby('列')['目标列'].mean()
- Split：按键切组 → Apply：每组算统计量 → Combine：拼回一张表。
- 双键分组 df.groupby(['A','B']) 得到多层索引，常用 .reset_index() 拍平。
- .agg() 可一次算多个统计量，还支持命名聚合：
    df.groupby('A').agg(均分=('rating','mean'), 本数=('book_id','count'))
- transform 返回与原表等长的结果（组内统计量广播回去），区别于聚合。
- 分组键中有 NaN 的行默认被跳过。

三、pivot_table 与 crosstab
------------------------------------------------------------------------
pd.pivot_table(df, index='行维度', columns='列维度', values='值列',
               aggfunc='mean', fill_value=0, margins=True)
- aggfunc 默认是 mean（与 Excel 透视表默认"计数"不同！）
- pd.crosstab(A, B) 是"计数版透视表"的便捷写法，适合频数分布。

四、cut / qcut：分箱
------------------------------------------------------------------------
pd.cut(x, bins=[边界列表], labels=[标签列表])   # 人为指定边界（默认左开右闭）
pd.qcut(x, q=5, labels=[...])                  # 按分位数切，每箱样本数接近
- 低于最小边界 / 高于最大边界的值会变成 NaN，注意边界要包住数据范围。
- 结果是 Categorical，可直接 value_counts() / groupby。

五、apply：自定义逻辑兜底
------------------------------------------------------------------------
df['新列'] = df['某列'].apply(函数)             # axis=0 按列
df['新列'] = df.apply(lambda row: ..., axis=1)  # axis=1 按行，row['列名'] 取值
- 能用向量化方法（map / np.where / .str.）就别用 apply，它性能最差但最灵活。

【今天的闭环任务】
1. 自建两张 CSV（出版社表 + 图书表）→ merge 拼成宽表；
2. 维度一：groupby 出版社+年份 → 平均评分、图书数；
3. 维度二：pivot_table 评分-年份-类别透视；
4. crosstab 出版社×类别频数；
5. cut 评分四档分箱、qcut 价格五分位分箱；
6. apply 造书名长度列 + 价格等级列；
7. 三个维度结果汇总写入 day30_report.md（已存在则不覆盖）。

【依赖与降级】
- 需要 pandas：没装时给出友好提示，并用标准库演示 groupby 核心思想。
- Python 3.7 兼容（未使用 3.8+ 语法如海象运算符）。
================================================================================
"""

import os
import sys

# 当天脚本与数据源都在本目录下，统一用绝对路径定位，避免"从哪里运行"影响结果
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOOKS_CSV = os.path.join(BASE_DIR, 'day30_books.csv')            # 自建图书表
PUBS_CSV = os.path.join(BASE_DIR, 'day30_publishers.csv')        # 自建出版社表
REPORT_MD = os.path.join(BASE_DIR, 'day30_report.md')            # 结果报告输出路径

# try/except 兜底：pandas 缺失时不崩溃，给出友好提示并降级演示
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False
    print('=' * 60)
    print('[提示] 当前环境没有安装 pandas，无法运行完整闭环流程。')
    print('       可执行安装命令：pip install pandas')
    print('       下面先用标准库演示 groupby 的核心思想（split-apply-combine）。')
    print('=' * 60)
    # 注意：这里不能直接调用 run_stdlib_demo()——函数定义在下方，
    # 调用统一放在文件末尾的 __main__ 入口，避免定义前调用报 NameError。


# ============================================================
# 主流程：完整 Pandas 闭环
# ============================================================
def main():
    if not HAS_PANDAS:
        return

    # ---------- 第 0 步：读取自建数据源 ----------
    # 只读取当天自建的两张表，绝不依赖任何旧数据文件
    books = pd.read_csv(BOOKS_CSV, encoding='utf-8')       # 图书表（含 2 条评分缺失）
    pubs = pd.read_csv(PUBS_CSV, encoding='utf-8')         # 出版社表
    print('图书表前 3 行：')
    print(books.head(3))
    print('出版社表：')
    print(pubs)

    # ---------- 第 1 步：merge 表连接 ----------
    # inner 连接：只保留两表 publisher_id 都存在的行（图书表的 id 全部能匹配上）
    df = pd.merge(books, pubs, on='publisher_id', how='inner')
    print('\n[merge] inner 连接后形状：%d 行 x %d 列' % (df.shape[0], df.shape[1]))

    # left 连接演示：以图书表为准；本例中都能匹配，行数与 inner 相同
    df_left = pd.merge(books, pubs, on='publisher_id', how='left')
    print('[merge] left 连接后行数：%d（与 inner 一致说明无孤儿记录）' % df_left.shape[0])

    # ---------- 数据准备：处理缺失评分 ----------
    # groupby 会自动跳过 NaN；这里用中位数填充，保证后面分箱不丢样本
    median_rating = df['rating'].median()                  # 评分中位数
    df['rating'] = df['rating'].fillna(median_rating)      # 用中位数填充缺失评分
    print('[清洗] 缺失评分已用中位数 %.2f 填充' % median_rating)

    # ---------- 第 2 步：groupby 分组聚合（维度一：出版社 + 年份） ----------
    # 双键分组 → 对 rating 和 book_id 各取需要的统计量 → reset_index 拍平多层索引
    g = (df.groupby(['publisher_name', 'pub_year'])
           .agg(均分=('rating', 'mean'),                   # 命名聚合：每组平均评分
                图书数=('book_id', 'count'))               # 命名聚合：每组图书数量
           .reset_index())                                 # 把多层索引拍平回普通列
    print('\n[groupby] 出版社 + 年份分组统计：')
    print(g)

    # 对比 transform：给原表加一列"同出版社的平均分"，行数不变（广播回去）
    df['pub_avg'] = df.groupby('publisher_name')['rating'].transform('mean')
    # transform 后的每行值 = 该行所属出版社的组内均分，可用来自做"高于/低于社均"判断

    # ---------- 第 3 步：pivot_table 透视表（维度二：评分-年份-类别） ----------
    # 行=出版年份，列=类别，单元格=平均评分；margins=True 加上全表行列合计
    pt = pd.pivot_table(df, index='pub_year', columns='category',
                        values='rating', aggfunc='mean',
                        fill_value=0, margins=True)
    print('\n[pivot_table] 评分-年份-类别透视表：')
    print(pt.round(2))

    # ---------- 第 4 步：crosstab 交叉表 ----------
    # 出版社 × 类别的图书数量频数表（crosstab 默认就是计数）
    ct = pd.crosstab(df['publisher_name'], df['category'])
    print('\n[crosstab] 出版社 x 类别 图书数量交叉表：')
    print(ct)

    # ---------- 第 5 步：cut / qcut 分箱 ----------
    # cut：人为指定评分边界，四档。数据范围 7.0~10，边界必须包住全部值
    bins = [7.0, 8.0, 8.5, 9.0, 10.0]
    labels = ['普通(7-8)', '良好(8-8.5)', '优秀(8.5-9)', '神作(9-10)']
    df['rating_level'] = pd.cut(df['rating'], bins=bins, labels=labels)
    # 分箱结果直接 value_counts 看每档数量
    rating_counts = df['rating_level'].value_counts().sort_index()
    print('\n[cut] 评分分箱结果：')
    print(rating_counts)

    # qcut：价格按五分位数切，每箱样本数大致相等（价格有长尾，比 cut 更均衡）
    df['price_level'] = pd.qcut(df['price'], q=5,
                                labels=['低', '偏低', '中', '偏高', '高'])
    print('\n[qcut] 价格五分位分箱：')
    print(df['price_level'].value_counts().sort_index())

    # ---------- 第 6 步：apply 自定义逻辑 ----------
    # 书名长度列：Series.apply 传内置函数即可
    df['title_len'] = df['title'].apply(len)               # 每个书名的字符数
    # 价格等级列：lambda + 多条件，业务规则按行自定义
    df['price_tag'] = df['price'].apply(
        lambda p: '贵' if p > 80 else ('中等' if p > 50 else '便宜'))
    print('\n[apply] 新增列后前 5 行（书名长度 / 价格等级）：')
    print(df[['title', 'title_len', 'price', 'price_tag']].head(5))

    # ---------- 第 7 步：三个维度结果写入报告（不覆盖已有文件） ----------
    write_report(df, g, pt, ct, rating_counts, median_rating)


def write_report(df, g, pt, ct, rating_counts, median_rating):
    """把三个维度的结果汇总成 markdown 报告；文件已存在则跳过，不覆盖。"""
    if os.path.exists(REPORT_MD):
        print('\n[报告] day30_report.md 已存在，遵守不覆盖规则，跳过写入。')
        return

    lines = []
    lines.append('# Day30 结果报告：Pandas 进阶闭环（出版社 + 年份分组 / 评分-年份透视 / 评分分箱）')
    lines.append('')
    lines.append('- 数据源：自建 day30_books.csv（30 行）+ day30_publishers.csv（5 行），merge 后 %d 行' % df.shape[0])
    lines.append('- 缺失评分处理：中位数 %.2f 填充（填充值参与后续统计与分箱）' % median_rating)
    lines.append('')
    # 维度一：groupby 结果
    lines.append('## 维度一：groupby 出版社 + 年份分组（均分 / 图书数）')
    lines.append('')
    lines.append('| 出版社 | 年份 | 均分 | 图书数 |')
    lines.append('|---|---|---|---|')
    for _, row in g.iterrows():                            # 逐行遍历分组结果
        lines.append('| %s | %d | %.2f | %d |'
                     % (row['publisher_name'], row['pub_year'],
                        row['均分'], row['图书数']))
    lines.append('')
    # 维度二：pivot_table 结果
    lines.append('## 维度二：pivot_table 评分-年份-类别透视（均值，含合计）')
    lines.append('')
    pt_r = pt.round(2)
    lines.append('| 年份 | ' + ' | '.join(str(c) for c in pt_r.columns) + ' |')
    lines.append('|---|' + '---|' * len(pt_r.columns))
    for idx, row in pt_r.iterrows():                       # 逐行输出透视表
        cells = [('%.2f' % v) if v != 0 else '-' for v in row.values]
        lines.append('| %s | ' % idx + ' | '.join(cells) + ' |')
    lines.append('')
    # 维度三：分箱结果
    lines.append('## 维度三：评分分箱（cut 四档）与价格分箱（qcut 五分位）')
    lines.append('')
    lines.append('| 评分档 | 数量 |')
    lines.append('|---|---|')
    for level, cnt in rating_counts.items():
        lines.append('| %s | %d |' % (level, cnt))
    lines.append('')
    price_counts = df['price_level'].value_counts().sort_index()
    lines.append('| 价格档(qcut) | 数量 |')
    lines.append('|---|---|')
    for level, cnt in price_counts.items():
        lines.append('| %s | %d |' % (level, cnt))
    lines.append('')
    lines.append('## 快读结论')
    lines.append('')
    # 自动找均分最高的出版社，给一条可解释结论
    best = g.groupby('publisher_name')['均分'].mean().idxmax()
    lines.append('1. 平均评分最高的出版社：%s（各年份均分均值最高）。' % best)
    top_level = rating_counts.idxmax()
    lines.append('2. 评分最集中的档位：%s，共 %d 本。' % (top_level, rating_counts.max()))
    lines.append('3. 计算机类书集中在清华社与机工社，文学类集中在人文社与译文社（见交叉表）。')
    lines.append('')

    with open(REPORT_MD, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print('\n[报告] 已写入：%s' % REPORT_MD)


# ============================================================
# 降级演示：没有 pandas 时，用标准库演示 groupby 的核心思想
# ============================================================
def run_stdlib_demo():
    """split-apply-combine 用 defaultdict 就能实现，帮助理解 groupby 本质。"""
    if not os.path.exists(BOOKS_CSV):
        print('[提示] 未找到自建数据源 %s，跳过演示。' % BOOKS_CSV)
        return

    # Split：按出版社 id 把行分到不同的"桶"里
    groups = {}                                            # {publisher_id: [(year, rating), ...]}
    with open(BOOKS_CSV, encoding='utf-8') as f:
        next(f)                                            # 跳过表头行
        for line in f:
            parts = line.strip().split(',')
            pid, year, rating = parts[2], parts[3], parts[6]
            if rating == '':                               # 缺失评分与 pandas 一样被跳过
                continue
            groups.setdefault(pid, []).append((year, float(rating)))

    # Apply + Combine：每桶求均分并拼成结果
    print('\n[标准库演示 groupby] 出版社 id → 平均评分 / 图书数：')
    for pid in sorted(groups):
        rows = groups[pid]
        avg = sum(r for _, r in rows) / len(rows)          # 每组的 mean
        print('  出版社 %s：均分 %.2f，图书 %d 本' % (pid, avg, len(rows)))
    print('\n这正是 groupby 的 split-apply-combine 三步：分桶 → 组内计算 → 拼回结果。')
    print('装好 pandas 后重新运行本脚本即可体验完整闭环。')


if __name__ == '__main__':
    if HAS_PANDAS:
        main()
    else:
        run_stdlib_demo()                                  # 无 pandas 时只跑降级演示
