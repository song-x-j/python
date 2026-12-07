import csv
import time
import random
import requests
from bs4 import BeautifulSoup

# ===== 1. 完整请求头配置 =====
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://book.douban.com/top250",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
}

base_url = "https://book.douban.com/top250"
all_data = []  # 存储所有爬取到的数据
success_count = 0
fail_count = 0
retry_count = 0

# ===== 2. 分页循环 =====
for page in range(3):
    start = page * 25
    url = f"{base_url}?start={start}"
    page_success = False

    # 页级重试：最多尝试3次（1次正常+2次重试）
    for attempt in range(3):
        try:
            # 随机延时
            time.sleep(random.uniform(1, 2))

            # 发送请求
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            response.encoding = "utf-8"

            soup = BeautifulSoup(response.text, "html.parser")
            book_list = soup.find_all("tr", class_="item")

            # ===== 3. 单本书提取 + 内层异常 =====
            for book in book_list:
                try:
                    # 提取字段
                    title_tag = book.find("div", class_="pl2").find("a")
                    title = title_tag.get("title", "").strip()

                    author_info = book.find("p", class_="pl").get_text(strip=True)

                    score = book.find("span", class_="rating_nums").get_text(strip=True)

                    people_num = book.find("span", class_="pl").get_text(strip=True)

                    cover_url = book.find("img").get("src", "")

                    # 组装数据
                    book_info = {
                        "书名": title,
                        "作者信息": author_info,
                        "评分": score,
                        "评价人数": people_num,
                        "封面链接": cover_url
                    }
                    all_data.append(book_info)
                    success_count += 1

                except Exception as e:
                    fail_count += 1
                    continue

            page_success = True
            print(f"第{page + 1}页爬取成功")
            break  # 成功就跳出重试循环

        except Exception as e:
            if attempt < 2:
                retry_count += 1
                print(f"第{page + 1}页第{attempt + 1}次请求失败，2秒后重试... 原因：{e}")
                time.sleep(2)
            else:
                print(f"第{page + 1}页重试2次全部失败，跳过")


try:
    with open("douban_book_top250.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["书名", "作者信息", "评分", "评价人数", "封面链接"])
        writer.writeheader()
        writer.writerows(all_data)
    print("\nCSV文件保存成功")
except Exception as e:
    print(f"\nCSV写入失败：{e}")

print("\n===== 爬取统计 =====")
print(f"处理页数：3页")
print(f"成功提取：{success_count} 本")
print(f"提取失败：{fail_count} 本")
print(f"触发重试：{retry_count} 次")