# ============================================
# Day23 爬虫案例2：爬豆瓣读书Top250前10本
# 跟电影那个类似，换个网站练练手
# ============================================

import requests
from bs4 import BeautifulSoup
import csv


def spider_books():
    """
    爬豆瓣读书Top250第一页
    """

    url = "https://book.douban.com/top250?start=0"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    # 发请求
    response = requests.get(url, headers=headers)
    print(f"状态码：{response.status_code}")

    # 解析网页
    soup = BeautifulSoup(response.text, "html.parser")

    # 找到所有图书条目
    books = soup.find_all("tr", class_="item")

    result = []
    for book in books:
        # 书名
        title = book.find("div", class_="pl2").find("a")["title"]

        # 评分
        rating = book.find("span", class_="rating_nums").text

        # 评价人数
        comment = book.find("span", class_="pl").text.strip().replace("(", "").replace(")", "").replace("人评价", "")

        result.append({
            "书名": title,
            "评分": float(rating),
            "评价人数": int(comment)
        })

    # 存CSV
    with open("douban_books_top10.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["书名", "评分", "评价人数"])
        writer.writeheader()
        writer.writerows(result)

    print(f"爬完了！{len(result)}本书，存到douban_books_top10.csv")


if __name__ == "__main__":
    spider_books()
