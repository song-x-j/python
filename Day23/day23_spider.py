# ============================================
# Day23 爬虫案例：requests静态网页爬取 + 存CSV
# 目标：爬豆瓣电影Top250前1页10部电影，存成CSV
# ============================================

# 导入需要的库
import requests                # 发网络请求的库，相当于浏览器
from bs4 import BeautifulSoup  # 解析HTML的库，从网页里抠数据
import csv                     # 写CSV文件的库


def spider_douban():
    """
    爬豆瓣电影Top250第一页
    比喻：requests负责"去饭馆点餐"，bs4负责"把菜从盘子里挑出来"
    """

    # 1. 目标网址：豆瓣电影Top250第一页
    url = "https://movie.douban.com/top250?start=0"

    # 2. 伪装浏览器请求头，否则豆瓣会反爬拒绝你
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    # 3. 发请求，获取网页源码
    response = requests.get(url, headers=headers)
    print(f"网页状态码：{response.status_code}")  # 200就是成功

    # 4. 用BeautifulSoup解析网页
    soup = BeautifulSoup(response.text, "html.parser")

    # 5. 找到所有电影条目（每部电影是一个class="item"的div）
    movies = soup.find_all("div", class_="item")

    # 6. 准备一个空列表存结果
    result = []

    # 7. 遍历每部电影，抠出需要的信息
    for movie in movies:
        # 电影标题：从class="title"的span里拿
        title = movie.find("span", class_="title").text

        # 评分：class="rating_num"的span
        rating = movie.find("span", class_="rating_num").text

        # 评价人数：从class="star"的div里，最后一个span
        star_div = movie.find("div", class_="star")
        comment_count = star_div.find_all("span")[-1].text.replace("人评价", "")

        # 把这一部电影存成字典，加到结果列表
        result.append({
            "电影名": title,
            "评分": float(rating),       # 转成数字，方便后面分析
            "评价人数": int(comment_count)  # 转成整数
        })

    # 8. 把结果存成CSV文件
    #    比喻：CSV就是用逗号分隔的文本表格，Excel能直接打开
    with open("douban_top10.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["电影名", "评分", "评价人数"])
        writer.writeheader()       # 写表头
        writer.writerows(result)   # 写所有行

    print(f"爬完了！共{len(result)}部电影，已存到douban_top10.csv")


# 程序入口
if __name__ == "__main__":
    spider_douban()
