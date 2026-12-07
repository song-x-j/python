# day18_string_split.py
# 主线案例3：字符串的高级替换与分割——re.sub / re.split
# 教材对应：《利用Python进行数据分析》字符串处理方法
# 用法：直接运行

import re  # 正则库

# ---------- 1. re.sub：高级替换（比str.replace更强大） ----------
# 场景：网页源码里的换行、标签混在一起，全部清掉
raw = "书名：<b>Python编程</b>\n\t价格：￥59.9\n\n\t\t（包邮）"
# r"<[^>]+>"：匹配HTML标签，替换成空串（删掉）
clean = re.sub(r"<[^>]+>", "", raw)
print("删掉标签后：", clean)
# r"\s+"：连续空白（换行/空格/制表符）替换成单个空格
clean2 = re.sub(r"\s+", " ", clean)
print("合并空白后：", clean2)

# ---------- 2. re.split：高级分割（比str.split更强） ----------
# 场景：一行数据里混着多种分隔符（空格、逗号、竖线、斜杠）
line = "余华 / 南海出版公司,1998-7| 18.80元"
# [/,|] 表示匹配/或,或|任意一个，\s*表示两边可有可无的空格
parts = re.split(r"\s*[/,|]\s*", line)
print("高级分割结果：", parts)

# 对比：普通split只能按一种分隔符
print("普通split按/切：", line.split("/"))

# ---------- 3. 组合应用：清洗图书信息 ----------
# 场景：爬虫拿到的作者信息串，一步到位拆成干净字段
info = "余华 / 南海出版公司 / 1998-7 / 18.80元"
fields = re.split(r"\s*/\s*", info)   # 按/切，自动处理两边的空格
print("作者：", fields[0])            # 第1段：作者
print("出版社：", fields[1])          # 第2段：出版社
print("年份：", fields[2])            # 第3段：年份
print("价格：", fields[3])            # 第4段：价格

# ---------- 4. 正则提取 ISBN（图书识别码） ----------
# ISBN格式：13位数字，中间可能有-，如 978-7-115-12345-6
book_text = "ISBN：978-7-115-54126-3，页数：450页"
isbn = re.search(r"ISBN[：:]\s*(\d{3}-\d-\d{3}-\d{5}-\d)", book_text)
if isbn:
    print("提取到ISBN：", isbn.group(1))  # 分组取出ISBN本体
