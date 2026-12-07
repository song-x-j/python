    # Day15 项目2：爬取书籍网站多页，存成 CSV
# 知识点：翻页爬取 + csv 写表格 + 循环拼接 URL

# 这行是：导入 requests，发请求拿网页
import requests

# 这行是：导入 BeautifulSoup，解析 HTML
from bs4 import BeautifulSoup

# 这行是：导入 csv，把数据存成 CSV 表格文件
# 用法：csv.writer(文件对象) 创建写入器，writerow(列表) 写一行
import csv

# 这行是：伪装浏览器请求头
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 这行是：创建空列表，存所有书籍数据
all_books = []

# 这行是：循环爬取前 5 页（这个网站共 50 页，先爬 5 页练手）
# 用法：range(1, 6) 生成 1,2,3,4,5
for page in range(1, 6):
    # 这行是：拼接每页的网址，第1页 page-1.html，第2页 page-2.html
    # 用法：f-string 把变量插进字符串
    url = f"https://books.toscrape.com/catalogue/page-{page}.html"

    # 这行是：发请求拿当前页
    response = requests.get(url, headers=headers)
    response.encoding = "utf-8"

    # 这行是：解析当前页 HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # 这行是：找到当前页所有书籍，每本书在 class="product_pod" 的 article 标签里
    books = soup.find_all("article", class_="product_pod")

    # 这行是：循环当前页的每本书
    for book in books:
        # 这行是：提取书名，在 h3 > a 标签的 title 属性里
        # 用法：对象.find(标签).find(子标签)["属性名"] 拿属性值
        title = book.find("h3").find("a")["title"]

        # 这行是：提取价格，在 class="price_color" 的 p 标签里
        price = book.find("p", class_="price_color").text

        # 这行是：提取评分，评分在 p 标签的 class 属性里
        # 用法：["class"] 返回列表，取第二个元素就是评分等级（One/Three/Five）
        star = book.find("p", class_="star-rating")["class"][1]

        # 这行是：把这本书的数据组装成列表（CSV 一行就是一个列表）
        row = [title, price, star]

        # 这行是：加到总列表
        all_books.append(row)

    # 这行是：打印当前页进度
    print(f"第 {page} 页爬取完成，已累计 {len(all_books)} 本")

# 这行是：打开 CSV 文件准备写入
# 用法：utf-8-sig 让 Excel 打开不乱码，newline="" 防止空行
with open("书籍数据.csv", "w", encoding="utf-8-sig", newline="") as f:
    # 这行是：创建 CSV 写入器
    writer = csv.writer(f)

    # 这行是：写表头（第一行列名）
    writer.writerow(["书名", "价格", "评分"])

    # 这行是：把所有书籍数据逐行写入
    # 用法：writerows(二维列表) 一次写多行
    writer.writerows(all_books)

# 这行是：打印最终结果
print(f"全部完成，共 {len(all_books)} 本书，已存入 书籍数据.csv")
