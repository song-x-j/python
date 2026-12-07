# -*- coding: utf-8 -*-
# Day 13 · 爬虫入门：requests 拿网页 + BeautifulSoup 提取数据
# 每行都有注释
# 练习网站：http://quotes.toscrape.com/ （专门给新手练爬虫的）

# 这行是：导入 requests 库（用来向网页发请求，拿数据）
# 用法：pip install requests 后才能用
import requests

# 这行是：导入 BeautifulSoup（用来从网页代码里提取我们要的内容）
# 用法：pip install beautifulsoup4 后才能用
from bs4 import BeautifulSoup

# 这行是：导入 csv 模块（把数据存成 CSV 文件，Excel能打开）
import csv

# ============================================================
# 案例①：请求网页，把标题和所有名言抓下来
# ============================================================
print("=== 案例①：爬取一个网页 ===")

# 这行是：目标网址（专门给新手练爬虫的网站，不会被封）
# 用法：把网址写成字符串
url = "http://quotes.toscrape.com/"

# 这行是：向服务器发请求，要这个网页
# 用法：requests.get(网址) 就像在浏览器里输入网址回车
# headers 伪装成浏览器，不然有些网站会拒绝
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
response = requests.get(url, headers=headers)

# 这行是：看看请求成功了没有
# 用法：response.status_code 是 200 就表示成功
print(f"网页状态码：{response.status_code}（200=成功）")

# 这行是：设置编码，防止中文乱码
response.encoding = "utf-8"

# 这行是：把网页代码交给 BeautifulSoup 解析
# 用法：BeautifulSoup(网页源代码, "html.parser")
# html.parser 是Python自带的解析器，不用额外装
soup = BeautifulSoup(response.text, "html.parser")

# 这行是：提取网页标题
# 用法：soup.title.text 就是 <title>标签里的文字
title = soup.title.text
print(f"网页标题：{title}")

# 这行是：找所有名言
# 用法：soup.find_all("span", class_="text") 找到所有 class="text" 的 span 标签
# class_ 后面有个下划线，因为 class 是Python关键字
quotes = soup.find_all("span", class_="text")
authors = soup.find_all("small", class_="author")

# 这行是：打印前3条名言
print("\n前3条名言：")
for i in range(3):
    print(f"  {quotes[i].text}")
    print(f"    —— {authors[i].text}")

print("-" * 50)


# ============================================================
# 案例②：把所有名言存成 CSV 文件（Excel能打开）
# ============================================================
print("=== 案例②：保存成CSV文件 ===")

# 这行是：打开/创建一个 CSV 文件
# 用法：open(文件名, "w", newline="", encoding="utf-8")
# newline="" 是防止 Windows 上 CSV 空行
# 注意：csv 存中文用 utf-8-sig，Excel打开才不会乱码
with open("quotes.csv", "w", newline="", encoding="utf-8-sig") as f:
    # 这行是：创建 CSV 写入器
    writer = csv.writer(f)

    # 这行是：写表头（第一行）
    writer.writerow(["名言", "作者"])

    # 这行是：把每条名言和作者写进去
    # 用法：zip(列表1, 列表2) 把两个列表一一配对
    for q, a in zip(quotes, authors):
        writer.writerow([q.text, a.text])

print(f"已保存 {len(quotes)} 条名言到 quotes.csv")
print("用Excel打开 quotes.csv 看看！")
