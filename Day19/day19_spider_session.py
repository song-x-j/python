# day19_spider_session.py
# 爬虫案例1：requests.Session() 会话维持——连续访问不丢失状态
# 教材对应：《Python3网络爬虫开发实战》requests高级用法
# 用法：需要联网；先运行 pip install requests（如果没装过）
import json

import requests  # 请求库
from bs4 import BeautifulSoup

# ---------- 1. 为什么要用 Session ----------
# 普通 requests.get() 每次都是"新客人"：服务器不记得你
# Session 是"同一个客人"：登录状态、Cookie、连接都能保持，还能复用连接更快
# 爬多页时用Session，成功率更高、速度更快、更不容易被识别

# ---------- 2. 创建 Session ----------
s = requests.Session()            # 创建一个会话对象（相当于"建立联系"）
s.headers.update({                # 会话级请求头：设置一次，之后所有请求都带
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
})

# ---------- 3. 用 Session 连续访问两页 ----------
for start in range(0,75,25):             # 豆瓣Top250第1页(start=0)、第2页(start=25)
    url = f"https://book.douban.com/top250?start={start}"  # 拼出页码URL
    resp = s.get(url, timeout=10) # 用会话对象发请求（自动带会话请求头）
    soup=BeautifulSoup(resp.text,'html.parser')
    print(soup.find_all('tr',class_='item'))
    print(resp.status_code)
    with open('sb.json','w',encoding='utf-8')as f:
        json.dump(f)
    print(f"第{start//25+1}页 状态码：{resp.status_code}，长度：{len(resp.text)} 字符")

# ---------- 4. 对比：普通请求（每次重新戴帽子） ----------
resp2 = requests.get(             # 普通请求：不经过Session
    "https://book.douban.com/top250?start=0",
    headers={"User-Agent": "Mozilla/5.0"},  # 每次都要手动带请求头
    timeout=10,
)
print(f"普通请求 状态码：{resp2.status_code}，长度：{len(resp2.text)} 字符")

# ---------- 5. Session 的隐藏能力：自动保存服务器下发的Cookie ----------
# 有些网站第一次访问会下发Cookie（如会话ID），Session会自动记住
s2 = requests.Session()                       # 新建一个会话
home = s2.get("https://www.baidu.com", timeout=10)  # 先访问一次（服务器可能下发Cookie）
print("Session 保存的 Cookie：", dict(s2.cookies))  # 查看会话自动记录的Cookie
