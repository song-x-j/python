# day19_spider_cookie.py
# 爬虫案例2：携带浏览器 Cookie，爬取登录后可见内容
# 教材对应：《Python3网络爬虫开发实战》Cookie处理
# 用法：需要联网；运行前先按下方"第0步"把真实Cookie填进 config.json

import requests  # 请求库

# ---------- 第0步：怎么拿到你自己的Cookie（重要） ----------
# 1. 用浏览器登录目标网站（比如豆瓣）
# 2. 按 F12 打开开发者工具 → 点 Network（网络）
# 3. 刷新页面，点第一个请求 → 找到 Request Headers（请求头）里的 Cookie 字段
# 4. 整段复制 Cookie 的值
# 5. 把 config.json 里 "cookie" 的值替换成你的（运行过一次 day19_config.py 会自动生成）

# ---------- 1. 从配置文件读取Cookie ----------
import json  # json库

with open("config.json", "r", encoding="utf-8") as f:  # 打开配置文件
    config = json.load(f)            # 读取配置字典
my_cookie = config["cookie"]         # 取出Cookie（占位值，需要你替换）

# ---------- 2. 不带Cookie访问 vs 带Cookie访问 ----------
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# 不带Cookie：网站把你当"游客"，很多内容看不到
resp_no_cookie = requests.get("https://book.douban.com/", headers=headers, timeout=10)
print(f"无Cookie访问：状态码 {resp_no_cookie.status_code}")

# 带Cookie：网站把你当"登录用户"，能看到登录后的内容
cookies = {}                         # 空的Cookie字典
for item in my_cookie.split(";"):    # Cookie以分号分隔，如 "k1=v1; k2=v2"
    if "=" in item:                  # 确保这一片有等号
        k, v = item.strip().split("=", 1)  # 按等号拆成 键 和 值（只拆第一个=）
        cookies[k] = v               # 组装成字典 {键: 值}
resp_cookie = requests.get("https://book.douban.com/", headers=headers, cookies=cookies, timeout=10)
print(f"带Cookie访问：状态码 {resp_cookie.status_code}")

# ---------- 3. 更推荐：用 Session + cookies 参数 ----------
s = requests.Session()               # 建会话
s.headers.update(headers)            # 设置请求头
s.cookies.update(cookies)            # 把Cookie挂到会话上（之后所有请求自动带）
resp_login = s.get("https://book.douban.com/", timeout=10)  # 会话自动带Cookie
print(f"Session+Cookie：状态码 {resp_login.status_code}")

# ---------- 4. 怎么验证"登录后可见" ----------
# 场景：有些页面游客访问返回302跳转或空内容，带Cookie返回200和真实内容
# 对比响应里有没有"登录"字样即可
text_login = resp_login.text        # 带Cookie的响应文本
print("页面包含「登录」字样：", "登录" in text_login)  # True=页面有登录入口（游客视角）
