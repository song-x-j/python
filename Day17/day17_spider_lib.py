# day17_spider_lib.py
# 爬虫案例1+2：封装爬虫工具库——get_page / parse_book_list / save_to_csv
# 教材对应：《Python3网络爬虫开发实战》第2章 requests + 第3章 BeautifulSoup 的函数封装
# 用法：本文件是工具库，不直接运行，由 day17_spider_main.py 等文件 import 使用

import requests  # requests：发HTTP请求，获取网页
from bs4 import BeautifulSoup  # BeautifulSoup：解析HTML
import csv  # csv：把结果写成表格文件

# 全局配置：请求头放在模块顶层，所有函数共用一份
# 这也是"配置文件"思想的雏形：改动伪装信息只改这一处
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",  # 声明接受中文，防止返回乱码或英文版
}

def get_page(url, timeout=10):
    # 封装1：发请求拿网页并解析成soup对象
    # 参数url：目标网页地址（位置参数）
    # 参数timeout：超时秒数，默认10秒（默认参数，可省略）
    # 返回值：BeautifulSoup对象；请求失败时返回None，方便调用方判断
    try:
        # requests.get：发送GET请求；headers带上伪装头；timeout防止网络卡死
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        # raise_for_status：状态码不是200就抛异常（如404、403）
        response.raise_for_status()
        # 指定编码为utf-8，防止中文乱码
        response.encoding = "utf-8"
        # 解析网页源码成soup对象并返回，调用方直接用它提取数据
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as e:
        # 异常处理：网络错误、超时、404、403等都会走到这里
        print(f"请求失败：{url}，原因：{e}")
        return None  # 失败返回None，调用方判断后跳过，不让程序崩溃

def parse_book_list(soup):
    # 封装2：解析豆瓣图书列表页，提取每本书的信息
    # 参数soup：get_page返回的BeautifulSoup对象
    # 返回值：图书信息列表，每本书是一个字典
    books = []  # 空列表，用来装解析结果
    # 豆瓣图书Top250页面结构：每本书都在<tr class="item">标签里
    for item in soup.find_all("tr", class_="item"):
        # 书名：在<div class="pl2">里的<a>标签的title属性中
        title_tag = item.find("a", title=True)  # 找带title属性的a标签
        title = title_tag["title"] if title_tag else "未知"  # 取title属性，找不到就给"未知"
        # 作者/出版社/年份：在<p class="pl">里，形如"余华 / 南海出版公司 / 1998-7 / 18.80元"
        pl_tag = item.find("p", class_="pl")
        info = pl_tag.text if pl_tag else ""  # 取标签里的纯文字
        # 评分：在<span class="rating_nums">里，形如"9.3"
        rating_tag = item.find("span", class_="rating_nums")
        score = rating_tag.text if rating_tag else "0"  # 取分数，没有就给"0"
        # 每本书存成字典，字段名清晰，后续好处理
        books.append({"书名": title, "作者信息": info, "评分": score})
    return books  # 返回整页解析结果

def save_to_csv(data, filename):
    # 封装3：把数据列表自动保存成CSV文件
    # 参数data：列表，元素是字典（每条记录一行）
    # 参数filename：保存的文件名
    # 返回值：无，只负责写文件并打印提示
    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        # utf-8-sig：带BOM，Excel打开中文不乱码；newline=""：防止Windows多空行
        writer = csv.writer(f)  # 创建CSV写入器
        if data:  # 有数据才写，空列表不写
            writer.writerow(data[0].keys())  # 表头：取第一条记录的键名
            for row in data:  # 逐条写入
                writer.writerow(row.values())  # 每条记录的值写一行
    print(f"已保存 {len(data)} 条数据到 {filename}")
def parse_author_info(text):
    parts=text.split('/')
    if len(parts)<3:
        return {'作者':'未知','出版社':'未知','出版年':'未知'}
    author=parts[0].strip()
    publisher=parts[1].strip()
    time=parts[2].strip()
    return {'作者':author,'出版社':publisher,'出版年':time}
def parse_book(text):
    parts=text.split('/')
    if len(parts)<3:
        return {'作者':'未知','出版社':'未知','出版时间':"未知"}
    author=parts[0].strip()

    publisher=parts[1].strip()
    time=parts[2].strip()
    return {'作者':author,'出版社':publisher,'出版时间':time}
info=parse_book('王小波 / 北京十月文艺出版社 / 2017-4 / 38.00元')
print(info)
