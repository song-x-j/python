# day19_spider_headers.py
# 爬虫案例3：补全完整浏览器指纹请求头，降低被识别概率
# 教材对应：《Python3网络爬虫开发实战》反爬与请求头伪装
# 用法：需要联网；运行后对比"只带UA"和"完整请求头"两种请求的服务器回显

import requests  # 请求库

# ---------- 1. 什么叫"浏览器指纹请求头" ----------
# 服务器能通过请求头判断"你是不是浏览器"：
#   · 只带User-Agent → 像脚本，容易被拦（403）
#   · 带上完整请求头（Accept、Language、Encoding、Referer...）→ 像真浏览器
# 完整请求头 = 浏览器真实发出的那组头部，F12 → Network 里能看到

# ---------- 2. 不完整请求头（只有UA，容易被识别） ----------
thin_headers = {                       # 简陋请求头
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",  # 只有UA
}
resp_thin = requests.get("https://book.douban.com/top250", headers=thin_headers, timeout=10)
print(f"简陋请求头：状态码 {resp_thin.status_code}")

# ---------- 3. 完整浏览器指纹请求头（推荐标准配置） ----------
full_headers = {                       # 完整请求头：从真实浏览器复制
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",  # 完整UA含浏览器内核信息
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",  # 接受的内容类型（浏览器都会带）
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",  # 语言偏好
    "Accept-Encoding": "gzip, deflate, br",  # 支持的压缩方式
    "Connection": "keep-alive",       # 连接保持
    "Upgrade-Insecure-Requests": "1", # 升级为安全请求（浏览器特征）
    "Sec-Fetch-Dest": "document",     # 请求目标类型（浏览器安全特征）
    "Sec-Fetch-Mode": "navigate",     # 请求模式
    "Sec-Fetch-Site": "none",         # 请求来源站
}
resp_full = requests.get("https://book.douban.com/top250", headers=full_headers, timeout=10)
print(f"完整请求头：状态码 {resp_full.status_code}，页面长度 {len(resp_full.text)} 字符")

# ---------- 4. 眼见为实：让服务器回显我们发送的请求头 ----------
# httpbin.org/headers 会把收到的请求头原样返回，方便对照
echo = requests.get("https://httpbin.org/headers", headers=full_headers, timeout=10)
echo_json = echo.json()                # 把返回的JSON转成字典
print("\n服务器收到的请求头（前4个）：")
for k, v in list(echo_json["headers"].items())[:4]:  # 遍历前4个请求头
    print(f"  {k}: {v}")               # 打印键值对

# ---------- 5. 总结：爬虫请求头三件套 ----------
# 1. User-Agent：必须完整（含浏览器版本）
# 2. Accept 系列：Accept / Accept-Language / Accept-Encoding
# 3. 安全特征：Sec-Fetch-*、Connection
# 以后写爬虫，直接复制这个 full_headers 用，比只带UA成功率高一截
