# -*- coding: utf-8 -*-
# Day 13 爬虫案例②：爬书店网站——书名、价格、评分
# 练习网站：http://books.toscrape.com/ （专门给新手练爬虫的书店）
# 每行都有注释

import requests
from bs4 import BeautifulSoup
import csv

# ============================================================
# 案例：爬第一页所有书籍的书名、价格、评分
# ============================================================
print("=== 爬书店网站 ===")

# 这行是：目标网址
url = "http://books.toscrape.com/"

# 这行是：伪装成浏览器访问
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 这行是：发请求拿网页
response = requests.get(url, headers=headers)
response.encoding = "utf-8"
print(f"状态码：{response.status_code}")

# 这行是：解析网页
soup = BeautifulSoup(response.text, "html.parser")

# 这行是：找到所有书籍
# 用法：每本书都在一个 <article class="product_pod"> 标签里
# find_all 找到所有这种标签
books = soup.find_all("article", class_="product_pod")
print(f"第一页共 {len(books)} 本书\n")

# 这行是：打开CSV准备存
with open("books.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["书名", "价格(英镑)", "评分"])

    # 这行是：遍历每本书
    for book in books:
        # 这行是：提取书名
        # 用法：h3 > a 里的 title 属性就是书名
        # 先找 h3 标签，再找里面的 a 标签，再取 title 属性
        title = book.h3.a["title"]

        # 这行是：提取价格
        # 用法：class="price_color" 的标签里是价格，去掉前面的英镑符号
        price = book.find("p", class_="price_color").text
        price = price.replace("£", "")   # 去掉英镑符号，只留数字

        # 这行是：提取评分（星数）
        # 用法：评分用 class 表示，比如 "star-rating Three" 就是3星
        # 我们取 class 列表里的第二个词
        rating_class = book.find("p", class_="star-rating")["class"]
        rating_word = rating_class[1]   # 比如 Three / One / Five
        # 把英文数字转成中文
        rating_map = {"One": "1星", "Two": "2星", "Three": "3星",
                      "Four": "4星", "Five": "5星"}
        rating = rating_map.get(rating_word, "未知")

        # 这行是：写入CSV
        writer.writerow([title, price, rating])

        # 这行是：打印前5本看看
        if books.index(book) < 5:
            print(f"  {title[:30]}... | £{price} | {rating}")

print(f"\n已保存 {len(books)} 本书到 books.csv")
print("用Excel打开 books.csv 看看！")
