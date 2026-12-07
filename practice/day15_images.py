# Day15 项目3：爬取图片网站，批量下载图片到本地文件夹
# 知识点：找 img 标签拿图片地址 + 二进制下载 + 创建文件夹 + 异常处理

# 这行是：导入 requests，既用来拿网页，也用来下载图片
import requests

# 这行是：导入 BeautifulSoup，解析网页找图片地址
from bs4 import BeautifulSoup

# 这行是：导入 os，用来创建文件夹存图片
# 用法：os.makedirs(文件夹名, exist_ok=True) 创建文件夹，已存在不报错
import os

# 这行是：伪装浏览器
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 这行是：目标网站（这个网站专门练爬虫，有很多书籍封面图片）
url = "https://books.toscrape.com/"

# 这行是：发请求拿首页
response = requests.get(url, headers=headers)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

# 这行是：创建文件夹存图片，文件夹名叫"下载的图片"
# 用法：exist_ok=True 表示文件夹已存在也不报错
os.makedirs("下载的图片", exist_ok=True)

# 这行是：找到页面上所有 img 标签（图片标签）
# 用法：soup.find_all("img") 拿到所有图片
imgs = soup.find_all("img")

# 这行是：计数器，给图片命名用
count = 1

# 这行是：循环每张图片
for img in imgs:
    # 这行是：提取图片地址，在 img 标签的 src 属性里
    # 用法：img["src"] 拿 src 属性值
    img_url = img["src"]

    # 这行是：判断是不是完整网址（有些是相对路径，要补全）
    # 用法：如果地址不以 http 开头，就拼上网站域名
    if not img_url.startswith("http"):
        # 这行是：把相对路径拼上网站域名，变成完整网址
        img_url = "https://books.toscrape.com/" + img_url

    try:
        # 这行是：发请求下载图片
        # 用法：requests.get(图片地址, stream=True) 流式下载
        img_response = requests.get(img_url, headers=headers, stream=True)

        # 这行是：拼出保存路径，文件名用序号，比如 1.jpg、2.jpg
        # 用法：os.path.join(文件夹, 文件名) 自动拼正确路径
        save_path = os.path.join("下载的图片", f"{count}.jpg")

        # 这行是：打开文件，用二进制写入模式
        # 用法：open(路径, "wb")，wb = write binary 写二进制（图片是二进制文件）
        with open(save_path, "wb") as f:
            # 这行是：把图片内容写入文件
            f.write(img_response.content)

        # 这行是：打印下载成功信息
        print(f"第 {count} 张图片下载成功：{save_path}")

        # 这行是：计数器加 1
        count += 1

    # 这行是：异常处理，某张图下载失败不影响其他图
    # 用法：try...except 捕获错误，程序不崩溃
    except Exception as e:
        # 这行是：打印失败原因
        print(f"第 {count} 张下载失败：{e}")

# 这行是：全部完成后打印总结
print(f"下载完成，成功 {count - 1} 张图片，存在 '下载的图片' 文件夹里")
