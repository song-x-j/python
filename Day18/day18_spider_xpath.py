# day18_spider_xpath.py
# 爬虫案例2：XPath解析——用 lxml+XPath 重写列表解析，对比 BS4
# 教材对应：《Python3网络爬虫开发实战》XPath章节
# 用法：直接运行；需要先执行 pip install lxml
# 核心：XPath用"路径表达式"定位元素，比BS4的find更接近"数据库查询"

import requests  # 发请求
from lxml import etree  # lxml：解析库，etree.HTML可以把HTML转成可查的树

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
response = requests.get("https://book.douban.com/top250?start=0", headers=headers, timeout=10)
response.encoding = "utf-8"

# 把网页源码转成lxml的树对象（注意：lxml自己处理HTML，不经过BS4）
tree = etree.HTML(response.text)

# ---------- XPath 基础语法 ----------
# // 表示"任意层级找"   / 表示"下一层"   [@class="xx"] 按class属性筛选
# [@title] 表示"必须有title属性"   /text() 取标签里的文字   /@title 取属性值

# 1. 找所有图书条目：//tr 任意位置找tr标签，[@class="item"]要求class等于item
items = tree.xpath('//tr[@class="item"]')
print(f"共找到 {len(items)} 本图书（XPath）")

# 2. 从第一个条目里取书名：.//a[@title] 表示在条目内部找带title的a标签，/@title取title属性
if items:
    title = items[0].xpath('.//a[@title]/@title')[0]   # xpath返回列表，[0]取第一个
    print("第1本书名（XPath）：", title)

# 3. 提取所有书的书名（列表推导式：对每个条目取书名）
titles = [item.xpath('.//a[@title]/@title')[0] for item in items]
print("前5本书名：", titles[:5])

# 4. 取评分：//span[@class="rating_nums"]/text()
scores = [item.xpath('.//span[@class="rating_nums"]/text()')[0] for item in items]
nums=[float(s)for s in scores if float(s)>=9.0]
high=list(filter(lambda s :float(s)>=9.0 ,scores))
print(len(high))


# for num in nums:
#     if num>9.0:
#         x.append(num)
#
#     print(len(x))
# ---------- 对比：同样的事 BS4 怎么写 ----------
from bs4 import BeautifulSoup  # 引入BS4做对比
soup = BeautifulSoup(response.text, "html.parser")
bs4_items = soup.find_all("tr", class_="item")
bs4_titles = [item.find("a", title=True)["title"] for item in bs4_items]
print("BS4同样拿到：", bs4_titles[:5])

# 小结：结果一样，写法不同
# - BS4：find/find_all（像"找东西"）
# - XPath：//tr[@class="item"]（像"按路径查"，批量筛选更强大）
print("\n两种方式结果一致 = 学会用两种武器解析网页")
