# -*- coding: utf-8 -*-
# Day 14 爬虫支线：翻页爬取——一次抓多页数据
# 练习网站：http://books.toscrape.com/ （书店网站，共50页）
# 核心思路：观察网址变化规律，用循环自动拼下一页网址

import requests
from bs4 import BeautifulSoup
import csv

# ============================================================
# 先教你怎么找"翻页网址规律"
# ============================================================
# 第1页网址：http://books.toscrape.com/catalogue/page-1.html
# 第2页网址：http://books.toscrape.com/catalogue/page-2.html
# 第3页网址：http://books.toscrape.com/catalogue/page-3.html
# 规律：只有 page-后面的数字在变！其他都一样
# 所以用 f-string 拼网址：f"http://books.toscrape.com/catalogue/page-{n}.html"

# ============================================================
# 案例①：爬前3页所有书的书名和价格
# ============================================================
print("=== 案例①：爬前3页书店 ===")

all_books = []   # 准备一个空列表，把3页的书都装这里

# 循环3次：n从1到3（range(1,4) = 1,2,3）
for n in range(1, 4):
    # 拼第n页的网址
    url = f"http://books.toscrape.com/catalogue/page-{n}.html"
    print(f"正在爬第{n}页：{url}")

    # 发请求（跟单页一样的套路）
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    response = requests.get(url, headers=headers)
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    # 找本页所有书
    books = soup.find_all("article", class_="product_pod")

    # 遍历本页每本书
    for book in books:
        title = book.h3.a["title"]
        price = book.find("p", class_="price_color").text.replace("£", "")
        all_books.append([title, price])   # 装进总列表

print(f"前3页共抓到 {len(all_books)} 本书\n")

# 存CSV
with open("books_3pages.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["书名", "价格(英镑)"])
    writer.writerows(all_books)   # writerows一次性写多行（列表套列表）

print("已保存到 books_3pages.csv")

print("-" * 50)


# ============================================================
# 案例②：爬quotes.toscrape.com前2页的名言
# ============================================================
print("=== 案例②：爬前2页名言 ===")

all_quotes = []

# quotes网站的翻页规律是：/page/1/  /page/2/  /page/3/
for n in range(1, 3):
    url = f"http://quotes.toscrape.com/page/{n}/"
    print(f"正在爬第{n}页：{url}")

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    response = requests.get(url, headers=headers)
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    quotes = soup.find_all("span", class_="text")
    authors = soup.find_all("small", class_="author")

    for q, a in zip(quotes, authors):
        all_quotes.append([q.text, a.text])

print(f"前2页共抓到 {len(all_quotes)} 条名言\n")

with open("quotes_2pages.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["名言", "作者"])
    writer.writerows(all_quotes)

print("已保存到 quotes_2pages.csv")

print("-" * 50)


# ============================================================
# 案例③：自己写一个"通用翻页函数"
# ============================================================
print("=== 案例③：封装翻页函数 ===")

def crawl_books(start_page, end_page):
    # 函数作用：爬书店从第start_page页到第end_page页
    # 参数start_page：开始页码
    # 参数end_page：结束页码（包含这一页）
    results = []
    for n in range(start_page, end_page + 1):
        url = f"http://books.toscrape.com/catalogue/page-{n}.html"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get(url, headers=headers)
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "html.parser")
        books = soup.find_all("article", class_="product_pod")
        for book in books:
            title = book.h3.a["title"]
            price = book.find("p", class_="price_color").text.replace("£", "")
            results.append([title, price])
    return results   # 把所有结果返回出去

# 调用函数：爬第5到第7页
data = crawl_books(5, 7)
print(f"爬第5~7页，共 {len(data)} 本书")
# 打印前3本看看
for row in data[:3]:
    print(f"  {row[0][:30]}... | £{row[1]}")

print("-" * 50)
print("Day14爬虫支线完成！核心：找网址规律 → for循环拼页码 → 每页存进总列表")
