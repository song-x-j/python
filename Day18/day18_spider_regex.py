# day18_spider_regex.py
# 爬虫案例1：正则提取——从作者信息串拆出作者、出版社、出版年份
# 教材对应：《Python3网络爬虫开发实战》正则表达式 + 爬虫实战
# 用法：直接运行；这段代码的思路和你欠着的练习4（parse_author_info）是同一套
# 注意：需要先运行 pip install requests bs4 lxml（如果没装过）

import re  # 正则库
import requests  # 发请求
from bs4 import BeautifulSoup  # 解析HTML

# 爬豆瓣图书Top250第一页（练习用的练手站，带UA伪装）
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
response = requests.get("https://book.douban.com/top250?start=0", headers=headers, timeout=10)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")  # 先交给BS4解析

# 取第一本书的作者信息串（形如"余华 / 南海出版公司 / 1998-7 / 18.80元"）
first_book = soup.find("tr", class_="item")            # 找到第一个图书条目
info_text = first_book.find("p", class_="pl").text     # 取出作者信息原文

print("原始信息串：", info_text)
# 用正则一次性拆分：\s*/\s* 表示"斜杠+两边可能有空格"
fields = re.split(r"\s*/\s*", info_text)
print("拆分结果：", fields)

# 如果字段够4段，说明数据完整，按位置取值
if len(fields) >= 3:
    author = fields[0]      # 第1段：作者
    publisher = fields[1]   # 第2段：出版社
    year = fields[2]        # 第3段：年份
    print(f"作者：{author} | 出版社：{publisher} | 年份：{year}")

# 进阶：不用BS4，直接用正则从整页HTML里提取第一本书的信息串
# re.search配合分组：()把需要的部分抓出来
html = response.text
m = re.search(r'<p class="pl">\s*(.*?)\s*</p>', html)   # .*?非贪婪：匹配到第一个</p>为止
if m:
    first_info = m.group(1)  # group(1)取括号里的内容
    print("纯正则提取的信息串：", first_info)
