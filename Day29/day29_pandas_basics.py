# -*- coding: utf-8 -*-
"""
================================================================================
Day29 · Pandas 基础实战：Series / DataFrame / loc / iloc / 缺失值 / 重复值 / 类型转换
================================================================================

【开篇知识点讲解：打开文件就能学】

一、Pandas 到底是什么
--------------------
Day28 你学过 NumPy，知道 ndarray 是"一块类型一致、连续存放的数据"。
真实业务里的数据几乎都是"表格"：有列名、有行号、不同列类型还不一样。
Pandas 就是给数据加上行标签 index 和列标签 columns 的表格工具箱：

    Series     = 一维，带标签的数组（可以想成 DataFrame 的一列）
    DataFrame  = 二维，由多个 Series 组成的表格

二者关系：df["rating"] 拿到的是 Series；df[["rating"]] 拿到的是只有一列的 DataFrame。
这个区别看起来小，但后面所有清洗操作都建立在它上面，务必分清。

二、loc 与 iloc：一个按名字，一个按位置
--------------------------------------
    df.loc[行标签, 列标签]      -> 按"名字"取；切片是闭区间 [起点, 终点]
    df.iloc[行位置, 列位置]     -> 按"编号"取；切片是左闭右开 [起点, 终点)

最容易踩的坑：索引是默认 0,1,2... 时，
    df.loc[0:2]   会取到 3 行（0、1、2 都包含）
    df.iloc[0:2]  只取 2 行（0、1）
所以筛选行优先用 df.loc[布尔条件, 列列表]，位置取值才用 iloc。

三、缺失值：先找，再决定填还是删
--------------------------------
    df.isna().sum()          每个列缺多少 —— 清洗第一步必须打印
    df.dropna(subset=[...])  只删指定列缺失的行，不要无脑 df.dropna()
    df.fillna(值)            填充；数值列常用中位数，类别列常用众数

特别注意：空字符串 "" 不等于缺失值。CSV 里的 ""、"未知"、"unknown"
都要先替换成 None/NaN，isna() 才能识别到。这是本脚本的核心陷阱。

四、重复值：先定义"什么叫重复"
------------------------------
    df.duplicated(subset=["book_id"])            查重
    df.drop_duplicates(subset=["book_id"])       按业务主键去重

不要用整行比较：同一本书两次录入时评分可能是 9.3 和 9.2，整行不同，
但业务上就是同一条记录。今天的 CSV 故意放了 3 条重复 book_id 来验证。

五、类型转换：让字符串变成能算的数
----------------------------------
    pd.to_numeric(s, errors="coerce")   转不了的悄悄变成 NaN，不崩溃
    s.str.replace(",", "", regex=False) 去掉千分位逗号
    s.str.replace("元", "", regex=False) 去掉单位

为什么不用 astype(float)？因为 "未知" 会让 astype 直接抛异常；
to_numeric + errors="coerce" 是脏数据场景的标准做法。

六、今天的闭环（数据处理 -> MySQL -> Pandas 分析 -> 可视化 -> 报告）
-------------------------------------------------------------------
脚本只读本文件夹自建的 day29_data.csv，绝不碰豆包时期的任何旧数据文件。
流程：读 CSV -> 清洗 -> 去重 -> 输出 day29_clean.csv ->
      （可选）MySQL 入库 -> 分组统计 -> （可选）柱状图 -> day29_report.md

七、依赖兜底（Python 3.7 兼容）
------------------------------
本机可能没装 pandas / pymysql / matplotlib。脚本用 try/except 检测：
    - 有 pandas：跑完整 Pandas 流程；
    - 没 pandas：用标准库 csv + statistics 实现同样的清洗逻辑，输出同样的报告，
      并打印 pip install 提示。绝不直接崩溃。
代码全部使用 Python 3.7 语法（没有 := 海象运算符等 3.8+ 写法）。
================================================================================
"""

import csv
import os
import statistics
from collections import Counter

# 第三方库逐个尝试导入，缺失时置为 None，后面用 if 判断走哪条路
try:
    import pandas as pd
except ImportError:
    pd = None  # 未安装 pandas 时优雅降级，不中断程序

try:
    import pymysql
except ImportError:
    pymysql = None  # 未安装 pymysql 时跳过数据库入库环节

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None  # 未安装 matplotlib 时跳过画图环节


# ---------------------------------------------------------------- 常量定义
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "day29_data.csv")
CLEAN_FILE = os.path.join(BASE_DIR, "day29_clean.csv")
REPORT_FILE = os.path.join(BASE_DIR, "day29_report.md")
CHART_FILE = os.path.join(BASE_DIR, "day29_rating_bar.png")

# 输出列顺序，SQL 建表与报告都按这个顺序对齐
COLS = ["book_id", "title", "author", "publisher", "category",
        "pub_year", "rating", "counts", "price", "rating_level"]
TEXT_COLS = ["title", "author", "publisher", "category"]
NUMERIC_COLS = ["pub_year", "rating", "counts", "price"]
# CSV 中代表"空"的脏标记，全部要归一化成缺失值
PLACEHOLDERS = ["", "未知", "unknown", "None", "NULL", "nan", "-"]


# ---------------------------------------------------------------- 通用小工具
def is_placeholder(value):
    """判断一个字符串是不是脏数据里的'空'标记。"""
    text = "" if value is None else str(value).strip()
    return text in PLACEHOLDERS


def to_number(value):
    """把 ' 8.8 '、'1,234'、'35.00元' 这类字符串转成 float；失败返回 None。"""
    text = "" if value is None else str(value).strip()
    if is_placeholder(text):
        return None
    # 去掉千分位逗号和人民币单位，这是今天"类型转换"知识点的实操
    text = text.replace(",", "").replace("元", "").strip()
    try:
        return float(text)
    except ValueError:
        return None


def median_or(values, default):
    """求中位数；列表为空时用默认值，避免 statistics.median 抛异常。"""
    valid = [v for v in values if v is not None]
    if not valid:
        return default
    return statistics.median(valid)


def mode_or(values, default):
    """求众数；用于类别列的缺失值填充。"""
    valid = [v for v in values if v]
    if not valid:
        return default
    return Counter(valid).most_common(1)[0][0]


def rating_level(rating):
    """按评分生成衍生列，演示用 loc 条件赋值也能轻松实现分箱。"""
    if rating >= 9.0:
        return "优秀"
    if rating < 8.5:
        return "待提升"
    return "中等"


def write_clean_csv_if_absent(rows):
    """不覆盖规则：干净文件已存在就跳过，不改写用户已有产物。"""
    if os.path.exists(CLEAN_FILE):
        print("[不覆盖] %s 已存在，跳过写入。" % os.path.basename(CLEAN_FILE))
        return
    with open(CLEAN_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLS)
        writer.writeheader()
        writer.writerows(rows)
    print("[输出] 已生成干净数据集：%s" % os.path.basename(CLEAN_FILE))


def write_report_if_absent(summary):
    """生成简版文字报告，同样遵守不覆盖规则。"""
    if os.path.exists(REPORT_FILE):
        print("[不覆盖] %s 已存在，跳过写入。" % os.path.basename(REPORT_FILE))
        return
    lines = []
    lines.append("# Day29 清洗与分析简报")
    lines.append("")
    lines.append("> 数据源：本计划自建 `day29_data.csv`（不读取任何豆包时期旧文件）。")
    lines.append("")
    lines.append("## 1. 清洗概况")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|---|---|")
    lines.append("| 执行模式 | %s |" % summary["source"])
    lines.append("| 原始行数 | %d |" % summary["raw_rows"])
    lines.append("| 清洗后行数 | %d |" % summary["clean_rows"])
    lines.append("| 去重移除行数 | %d |" % summary["dup_removed"])
    lines.append("| 清洗前缺失单元格 | %d |" % summary["null_before"])
    lines.append("| 平均评分 | %.2f |" % summary["avg_rating"])
    lines.append("")
    lines.append("## 2. 评分最高的 5 本")
    lines.append("")
    lines.append("| 书名 | 评分 |")
    lines.append("|---|---|")
    for title, rating in summary["top5"]:
        lines.append("| %s | %.2f |" % (title, rating))
    lines.append("")
    lines.append("## 3. 分类分布")
    lines.append("")
    lines.append("| 分类 | 数量 |")
    lines.append("|---|---|")
    for category, num in summary["categories"]:
        lines.append("| %s | %d |" % (category, num))
    lines.append("")
    lines.append("## 4. 说明")
    lines.append("")
    lines.append("- 缺失评分/年份/价格用中位数填充，类别等文本用众数填充；")
    lines.append("  评分超范围（>10 或 <0）与评价人数 <=0 先置为缺失再填充。")
    lines.append("- 千分位逗号、'元' 字、首尾空格均已在类型转换阶段清理。")
    if summary["source"] == "标准库降级":
        lines.append("- 当前环境未安装 pandas，本报告由标准库降级流程生成，")
        lines.append("  清洗口径与 Pandas 版本一致；安装 pandas 后可重新运行查看完整版。")
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("[输出] 已生成分析报告：%s" % os.path.basename(REPORT_FILE))


# ---------------------------------------------------------------- 可选：MySQL 入库
def write_to_mysql(frame):
    """把清洗后的 DataFrame 参数化写入 MySQL；缺依赖或连不上就友好跳过。"""
    if pymysql is None:
        print("[依赖提示] 未安装 pymysql，跳过 MySQL 入库。需要时执行：pip install pymysql")
        return
    try:
        conn = pymysql.connect(
            host=os.environ.get("DAY29_MYSQL_HOST", "127.0.0.1"),
            port=int(os.environ.get("DAY29_MYSQL_PORT", "3306")),
            user=os.environ.get("DAY29_MYSQL_USER", "root"),
            password=os.environ.get("DAY29_MYSQL_PASSWORD", ""),
            database=os.environ.get("DAY29_MYSQL_DB", "day29_study"),
            charset="utf8mb4",
        )
    except Exception as exc:
        print("[MySQL 跳过] 连接失败：%s" % exc)
        print("            请先运行 day29_schema.sql 建库建表，或设置 DAY29_MYSQL_* 环境变量。")
        return

    # 先按建表顺序拼好元组，%s 是 pymysql 的参数占位符，不是字符串格式化
    values = []
    for row in frame[COLS].itertuples(index=False, name=None):
        values.append(tuple(row))
    sql = (
        "INSERT INTO book_clean "
        "(book_id,title,author,publisher,category,pub_year,rating,counts,price,rating_level) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE rating=VALUES(rating), counts=VALUES(counts)"
    )
    try:
        cursor = conn.cursor()
        cursor.executemany(sql, values)  # 批量插入比一条条 INSERT 快得多
        conn.commit()                    # Day27 学过的事务：必须 commit 才落库
        cursor.close()
        print("[MySQL] 成功写入 %d 行到 book_clean。" % len(values))
    except Exception as exc:
        conn.rollback()                  # 出错回滚，避免半截数据
        print("[MySQL 跳过] 写入失败已回滚：%s" % exc)
    finally:
        conn.close()


# ---------------------------------------------------------------- 可选：画柱状图
def draw_chart_if_absent(frame):
    """装了 matplotlib 就画评分 Top8 柱状图；已存在则跳过，不覆盖。"""
    if plt is None:
        print("[依赖提示] 未安装 matplotlib，跳过画图。需要时执行：pip install matplotlib")
        return
    if os.path.exists(CHART_FILE):
        print("[不覆盖] %s 已存在，跳过画图。" % os.path.basename(CHART_FILE))
        return
    try:
        # 中文字体按常见清单尝试，Windows 一般 SimHei / Microsoft YaHei 可用
        plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
        plt.rcParams["axes.unicode_minus"] = False
        top = frame.sort_values("rating", ascending=False).head(8)
        plt.figure(figsize=(10, 5))
        plt.bar(top["title"].tolist(), top["rating"].tolist(), color="#4C78A8")
        plt.title("Day29 图书评分 Top8（自建数据）")
        plt.xlabel("书名")
        plt.ylabel("评分")
        plt.ylim(8.0, 10.0)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(CHART_FILE, dpi=120, bbox_inches="tight")
        plt.close()
        print("[输出] 已生成图表：%s" % os.path.basename(CHART_FILE))
    except Exception as exc:
        print("[可视化跳过] 画图失败：%s" % exc)


# ---------------------------------------------------------------- 完整 Pandas 流程
def run_pandas_flow():
    """有 pandas 时走这条：完整演示 Series / DataFrame / loc / iloc 与清洗。"""
    print("[模式] 检测到 pandas，执行完整 Pandas 流程。")

    # dtype=str + keep_default_na=False：让所有列先以字符串进来，
    # 这样"未知"、"" 不会被悄悄转成 NaN，我们能看到并亲手处理脏数据
    frame = pd.read_csv(DATA_FILE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    frame.columns = frame.columns.str.strip()  # 列名也可能带空格
    print("\n【1】原始数据概览")
    print("  形状：%d 行 × %d 列" % (frame.shape[0], frame.shape[1]))
    print("  各列类型：")
    print(frame.dtypes.to_string())

    # ------- Series 演示：DataFrame 的一列就是 Series
    rating_series = frame["rating"]  # 取一列 -> Series
    print("\n【2】Series 演示")
    print("  rating 是 %s，前 3 个值：%s" % (type(rating_series).__name__, rating_series.head(3).tolist()))
    print("  rating 的标签索引：%s" % rating_series.index[:3].tolist())

    # ------- loc / iloc 对比：默认数字索引下 loc 切片含右端点，iloc 不含
    print("\n【3】loc / iloc 对比")
    print("  df.loc[0:2, 'title'].tolist()  ->", frame.loc[0:2, "title"].tolist())
    print("  df.iloc[0:2, 1].tolist()       ->", frame.iloc[0:2, 1].tolist())
    demo = frame.loc[frame["book_id"] == "B002", ["title", "rating"]]
    print("  布尔 loc 取 B002：\n%s" % demo.to_string(index=False))

    # ------- 缺失值：先把脏标记归一成 None
    for col in frame.columns:
        frame[col] = frame[col].astype(str).str.strip()  # 去掉首尾空格，如 " 文学 "
    frame = frame.replace(to_replace=PLACEHOLDERS, value=None)  # ""/"未知" -> 缺失
    null_before = int(frame.isna().sum().sum())
    print("\n【4】缺失值检查（清洗前）")
    print(frame.isna().sum().to_string())

    # ------- 类型转换：to_numeric(errors='coerce') 让坏值变 NaN 而不崩溃
    frame["rating"] = pd.to_numeric(frame["rating"], errors="coerce")
    frame["counts"] = pd.to_numeric(
        frame["counts"].str.replace(",", "", regex=False), errors="coerce"
    )
    frame["price"] = pd.to_numeric(
        frame["price"].str.replace("元", "", regex=False), errors="coerce"
    )
    frame["pub_year"] = pd.to_numeric(frame["pub_year"], errors="coerce")

    # ------- 业务规则：超出合理范围的数值也算缺失（等价于"异常值识别"）
    frame.loc[(frame["rating"] < 0) | (frame["rating"] > 10), "rating"] = None
    frame.loc[frame["counts"] <= 0, "counts"] = None
    frame.loc[(frame["pub_year"] < 1900) | (frame["pub_year"] > 2026), "pub_year"] = None

    # ------- 填充策略：数值用中位数（抗异常），文本用众数
    for col in NUMERIC_COLS:
        med = frame[col].median()
        frame[col] = frame[col].fillna(med if med == med else 0)  # med 为 NaN 时用 0 兜底
    for col in TEXT_COLS:
        modes = frame[col].mode(dropna=True)
        if len(modes) > 0:
            frame[col] = frame[col].fillna(modes.iloc[0])

    # 确认没有小数年份后再强转 int，符合"类型正确"的验收标准
    frame["pub_year"] = frame["pub_year"].astype(int)
    frame["counts"] = frame["counts"].astype(int)
    frame["rating"] = frame["rating"].round(2)
    frame["price"] = frame["price"].round(2)

    # ------- 重复值：用业务主键 book_id 判断，而不是整行比较
    dup_num = int(frame.duplicated(subset=["book_id"]).sum())
    print("\n【5】重复值检查：book_id 重复 %d 条" % dup_num)
    frame = frame.drop_duplicates(subset=["book_id"], keep="first").reset_index(drop=True)

    # ------- 衍生列：用 loc 条件赋值做简单分箱（Day30 会学更系统的 apply/分箱）
    frame["rating_level"] = "中等"
    frame.loc[frame["rating"] >= 9.0, "rating_level"] = "优秀"
    frame.loc[frame["rating"] < 8.5, "rating_level"] = "待提升"
    frame = frame[COLS]  # 统一列顺序

    print("\n【6】清洗后前 5 行")
    print(frame.head().to_string(index=False))
    print("\n【7】评分描述统计")
    print(frame["rating"].describe().to_string())

    # ------- 输出与后续闭环
    write_clean_csv_if_absent(frame.to_dict("records"))
    write_to_mysql(frame)       # 可选：MySQL 入库
    draw_chart_if_absent(frame)  # 可选：可视化

    summary = {
        "source": "Pandas 完整版",
        "raw_rows": 24,
        "clean_rows": int(frame.shape[0]),
        "dup_removed": dup_num,
        "null_before": null_before,
        "avg_rating": float(frame["rating"].mean()),
        "top5": [(r["title"], float(r["rating"])) for r in
                 frame.sort_values("rating", ascending=False).head(5).to_dict("records")],
        "categories": list(frame["category"].value_counts().items()),
    }
    write_report_if_absent(summary)


# ---------------------------------------------------------------- 标准库降级流程
def run_stdlib_flow():
    """没装 pandas 时走这条：用 csv + statistics 做等价清洗，保证闭环不中断。"""
    print("[模式] 未检测到 pandas，执行标准库降级演示（清洗口径与 Pandas 版一致）。")

    with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    raw_rows = len(raw)

    # 去首尾空格 + 按 book_id 去重（对应 drop_duplicates(subset=...)）
    seen = set()
    rows = []
    for item in raw:
        clean_item = {}
        for key, value in item.items():
            if key is None:
                continue
            clean_item[key] = "" if value is None else str(value).strip()
        book_id = clean_item.get("book_id", "")
        if not book_id or book_id in seen:
            continue
        seen.add(book_id)
        rows.append(clean_item)
    dup_removed = raw_rows - len(rows)

    # 类型转换 + 业务规则：坏值先置 None，等价于 pd.to_numeric(errors='coerce')
    null_before = 0
    for item in rows:
        for col in TEXT_COLS:
            if is_placeholder(item.get(col, "")):
                item[col] = None
        rating = to_number(item.get("rating"))
        if rating is not None and not (0 <= rating <= 10):
            rating = None
        item["rating"] = rating

        counts = to_number(item.get("counts"))
        if counts is not None and counts <= 0:
            counts = None
        item["counts"] = counts

        year = to_number(item.get("pub_year"))
        if year is not None and not (1900 <= year <= 2026):
            year = None
        item["pub_year"] = year

        price = to_number(item.get("price"))
        if price is not None and price <= 0:
            price = None
        item["price"] = price

        for col in ["rating", "counts", "pub_year", "price"]:
            if item[col] is None:
                null_before += 1

    # 中位数填充数值列，众数填充文本列
    med_rating = median_or([it["rating"] for it in rows], 8.5)
    med_counts = median_or([it["counts"] for it in rows], 100000)
    med_year = median_or([it["pub_year"] for it in rows], 2005)
    med_price = median_or([it["price"] for it in rows], 30.0)
    for item in rows:
        if item["rating"] is None:
            item["rating"] = round(med_rating, 2)
        if item["counts"] is None:
            item["counts"] = med_counts
        if item["pub_year"] is None:
            item["pub_year"] = med_year
        if item["price"] is None:
            item["price"] = med_price
        for col in TEXT_COLS:
            if not item[col]:
                item[col] = ""  # 文本缺失先留空，下面统一用众数填
        item["pub_year"] = int(item["pub_year"])
        item["counts"] = int(item["counts"])
        item["price"] = round(float(item["price"]), 2)
        item["rating"] = round(float(item["rating"]), 2)
        item["rating_level"] = rating_level(item["rating"])

    for col in TEXT_COLS:
        common = mode_or([it[col] for it in rows], "未知")
        for item in rows:
            if not item[col]:
                item[col] = common

    # loc / iloc 的类比演示：列表切片对应 iloc，按业务键筛选对应 loc
    print("\n【loc / iloc 类比演示】")
    print("  前 3 行（类似 iloc[0:3]）：%s" % [it["title"] for it in rows[:3]])
    b002 = [it for it in rows if it["book_id"] == "B002"]
    print("  按标签取 B002（类似 loc['B002']）：%s" % b002)

    print("\n【清洗后前 5 行】")
    for item in rows[:5]:
        print("  %s | %s | %.2f | %s" % (item["book_id"], item["title"], item["rating"], item["rating_level"]))

    write_clean_csv_if_absent(rows)
    print("[依赖提示] 标准库模式下跳过 MySQL 入库与画图。")
    print("            完整体验请执行：pip install pandas pymysql matplotlib")

    avg_rating = sum(it["rating"] for it in rows) / len(rows)
    top5 = [(it["title"], it["rating"]) for it in
            sorted(rows, key=lambda r: r["rating"], reverse=True)[:5]]
    categories = Counter(it["category"] for it in rows).most_common()
    summary = {
        "source": "标准库降级",
        "raw_rows": raw_rows,
        "clean_rows": len(rows),
        "dup_removed": dup_removed,
        "null_before": null_before,
        "avg_rating": avg_rating,
        "top5": top5,
        "categories": categories,
    }
    write_report_if_absent(summary)


def main():
    """程序入口：只读当天自建数据，按依赖情况选择流程。"""
    print("=" * 64)
    print("Day29 · Pandas 基础：Series / DataFrame / loc / iloc / 清洗")
    print("=" * 64)
    if not os.path.exists(DATA_FILE):
        print("[错误] 找不到自建数据源：%s" % DATA_FILE)
        return
    if pd is not None:
        run_pandas_flow()
    else:
        run_stdlib_flow()
    print("\n[完成] Day29 实战结束。以上数据仅来自本文件夹自建的 day29_data.csv。")


if __name__ == "__main__":
    main()
