# Day15 项目1：爬取名言网站，存成 JSON
# 知识点：requests 发请求 + BeautifulSoup 解析 + json.dump 存文件

# 这行是：导入 requests 模块，用来发 HTTP 请求拿网页内容
# 用法：requests.get(url) 发送 GET 请求，返回响应对象
import requests

# 这行是：导入 BeautifulSoup，用来解析 HTML 网页，提取想要的内容
# 用法：BeautifulSoup(网页文本, "html.parser") 创建解析对象
from bs4 import BeautifulSoup

# 这行是：导入 json 模块，用来把数据存成 JSON 文件
# 用法：json.dump(数据, 文件对象, ensure_ascii=False, indent=2)
import json

# 这行是：定义要爬取的网址
# 用法：把目标网站的 URL 写成字符串变量
url = "https://quotes.toscrape.com/"

# 这行是：伪装成浏览器，不然有些网站会拒绝爬虫
# 用法：字典格式，"User-Agent" 填浏览器标识
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 这行是：发送 GET 请求，拿到网页响应
# 用法：requests.get(网址, headers=请求头)
response = requests.get(url, headers=headers)

# 这行是：设置响应编码为 utf-8，防止中文乱码
response.encoding = "utf-8"

# 这行是：用 BeautifulSoup 解析网页 HTML
# 用法：BeautifulSoup(响应文本, 解析器)
soup = BeautifulSoup(response.text, "html.parser")

# 这行是：找到所有 class="quote" 的 div 标签，每个里面包含一条名言
# 用法：soup.find_all(标签名, class_=类名)，注意 class 后面有下划线
quotes = soup.find_all("div", class_="quote")

# 这行是：创建空列表，用来存所有名言数据
result = []

# 这行是：循环遍历每一条名言
for q in quotes:
    # 这行是：提取名言文本，在 class="text" 的 span 标签里
    text = q.find("span", class_="text").text

    # 这行是：提取作者名，在 class="author" 的 small 标签里
    author = q.find("small", class_="author").text

    # 这行是：提取所有标签，用列表推导式取出每个标签的文字
    tags=[]
    for t in q.find_all('a',class_='tags'):
        try:
            tags.append(t.text.strip())
        except:
            continue
    # 这行是：把一条名言组装成字典
    item = {
        "名言": text,
        "作者": author,
        "标签": tags
    }

    # 这行是：加到结果列表
    result.append(item)

# 这行是：打开文件，写入 JSON
# 用法：with open(文件名, 写入模式, 编码) as 文件对象
with open("名言.json", "w", encoding="utf-8") as f:
    # 这行是：ensure_ascii=False 让中文正常显示，indent=2 缩进排版好看
    json.dump(result, f, ensure_ascii=False, indent=2)

# 这行是：打印爬取数量
print(f"爬取完成，共 {len(result)} 条名言，已存入 名言.json")
