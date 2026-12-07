# day18_spider_images.py
# 爬虫案例3：资源筛选——提取页面所有图片链接，筛选高清海报
# 教材对应：《Python3网络爬虫开发实战》图片下载 + 正则筛选
# 用法：直接运行（只打印链接，不下载）

import requests  # 发请求
from bs4 import BeautifulSoup  # 解析HTML
import re  # 正则，用来判断链接特征

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
response = requests.get("https://book.douban.com/top250?start=0", headers=headers, timeout=10)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

# ---------- 1. 找出页面上所有图片 ----------
imgs = soup.find_all("img")   # find_all("img")：抓所有img标签
print(f"页面上一共 {len(imgs)} 张图片")

# 遍历每张图，取出src（图片地址）
src_list = [img.get("src") for img in imgs]   # get("src")：取src属性，没有则None
print("所有图片地址：")
for s in src_list:
    print("  ", s)

# ---------- 2. 筛选"高清海报" ----------
# 思路：豆瓣图书封面图地址里有固定特征，可以用关键词/正则过滤
# 封面大图URL通常较完整、含book，小图标是缩略图
hd_posts = []  # 存筛选出的高清图
for s in src_list:
    if s is None:
        continue  # 没有地址的跳过
    # 筛选规则：链接以https开头（完整外链），且包含"book"关键词（图书封面特征）
    if s.startswith("https") and "book" in s:
        hd_posts.append(s)

print(f"\n筛选出的封面图（含book的https链接）共 {len(hd_posts)} 张：")
for s in hd_posts[:5]:
    print("  ", s)
print()

# ---------- 3. 正则筛选：按图片尺寸特征 ----------
# 有些网站图片链接带尺寸参数，如 xxx_200x300.jpg，正则能提取尺寸数字
# 模拟一个带尺寸参数的链接列表（示例数据）
demo_links = [
    "https://img.shop.com/poster_200x300.jpg",
    "https://img.shop.com/poster_800x1200.jpg",
    "https://img.shop.com/icon_50x50.jpg",
]
# (\d+)x(\d+)：分组提取宽和高
for link in demo_links:
    m = re.search(r"_(\d+)x(\d+)", link)   # 找"_宽x高"模式
    if m:
        w, h = int(m.group(1)), int(m.group(2))   # 转成数字比较
        # 宽≥500就算高清海报
        label = "高清海报" if w >= 500 else "缩略图"
        print(f"{link} → {w}x{h} → {label}")
