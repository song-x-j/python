# -*- coding: utf-8 -*-
# Day14 练习题参考答案（做完自己的再看！）
# 练习2：爬书店前3页，加库存状态

import requests
from bs4 import BeautifulSoup
import csv

all_books = []

# 翻前3页
for n in range(1, 4):
    url = f"http://books.toscrape.com/catalogue/page-{n}.html"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    response = requests.get(url, headers=headers)
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    books = soup.find_all("article", class_="product_pod")
    for book in books:
        title = book.h3.a["title"]
        price = book.find("p", class_="price_color").text.replace("£", "")
        # 库存状态：在<p class="instock availability">里
        # .strip()去掉前后的空格、换行、空行
        stock = book.find("p", class_="instock availability").text.strip()
        all_books.append([title, price, stock])

# 存CSV
with open("books_with_stock.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["书名", "价格(英镑)", "库存状态"])
    writer.writerows(all_books)

print(f"共抓{len(all_books)}本书")
print("前5本：")
for row in all_books[:5]:
    print(f"  {row[0][:30]}... | £{row[1]} | {row[2]}")
