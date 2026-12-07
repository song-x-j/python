# import re
# text = "联系人：张三，电话13812345678；李四，电话13998765432；邮箱zhangsan@mail.com"
# phones=re.findall(r'\d{11}',text)
# print(phones)
# emails=re.findall(r'[\w]+@[\w]+\w\.',text)
# three=re.findall(r'(\d{3})\d{8}',text)
# print(three)
# def parse_book(text):
#     parts=re.split(r'\s*/\s*',text)
#     if len(parts)>=3:
#         author=parts[0]
#         site=parts[1]
#         time=parts[2]
#         s={'作者':author,'位置':site,'时间':time}
#         return s
#     if len(parts)<3:
#         return {'作者':'未知','时间':'未知','出版社':'未知'}
# print(parse_book("莫言 / 作家出版社 / 2012-10 / 35.00元"))  # 正常数据
# print(parse_book("余华 / 南海出版公司 / 1998-7 "))   # 正常数据
# print(parse_book("只有作者"))                                 # 残缺数据 → 应兜底
# print(parse_book(""))
import re
import csv
from  bs4 import BeautifulSoup
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
response = requests.get("https://book.douban.com/top250?start=0", headers=headers, timeout=10)
response.encoding = "utf-8"
covers=[]
for item  in soup.find_all('tr',class_='item'):
    img=item.find['img']
    if img and img.get('src'):
        covers.append(img['src'])
print('共提取页面',len(covers),'张')
for c in covers[:5]:
    print("  ",c)
for c in covers[:5]:
    nums=re.findall(r'\d+',c)
for c in covers[:5]:
    m=re.search(r'(\d+)x(\d+)',c)
    if m:
        print(f'{m.group(1)}x{m.group(2)}={m.group(1)*m.group(2)}'
              )
    else:
        print('无参数')





import requests           # 发请求
from bs4 import BeautifulSoup  # 解析HTML
import re                 # 正则库

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
response = requests.get("https://book.douban.com/top250?start=0", headers=headers, timeout=10)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

# ---- 第1步：提取所有封面大图 ----
covers = []                                    # 存封面链接的空列表
for item in soup.find_all("tr", class_="item"):  # 遍历每本书的条目（和Day18主线XPath案例同一个选择器）
    img = item.find("img")                     # 条目里的第一张图就是封面
    if img and img.get("src"):                 # 有img且有地址才处理
        covers.append(img["src"])              # 封面链接加入列表

print("共提取封面：", len(covers), "张")
for c in covers[:5]:                           # 打印前5张
    print("  ", c)

# ---- 第2步：用正则提取链接里的数字 ----
print("\n每个链接里的数字：")
for c in covers[:5]:                           # 只看前5张
    nums = re.findall(r"\d+", c)               # 找出链接里所有连续数字
    print(f"  {nums}  ← {c}")

# ---- 第3步（加分项）：判断哪些链接带尺寸参数 ----
print("\n带尺寸参数的链接：")
for c in covers[:5]:
    m = re.search(r"(\d+)x(\d+)", c)           # 找"数字x数字"（如200x300）
    if m:
        print(f"  {c} → {m.group(1)}x{m.group(2)}")  # 输出宽x高
    else:
        print(f"  {c} → 无尺寸参数")
