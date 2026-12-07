# import re
# text='张三13235559496 来电咨询李四13666677755 回复,王五12995855889 投诉'
# phones=re.findall(r'\d{11}',text)
# print('原文',text)
# print(f'找到电话之后的:{phones}')
# print('提取价格')
# text1='手机原价5555050yuan，现在活动价88688yuan，配件另说688yuan，耳机199yuan'
# prices=re.findall(r'\d+yuan',text1)
# print('原文',text1)
# print(f'提取出的价格{prices}')
# only_number=re.findall(r'(\d+)yuan',text1)
# nums=[int(num)for num in only_number ]
# print(nums)
# print(type(nums[0]))
# for i in nums:
#     print(i)
# print('案例三提取邮箱')
# text2='联系方式：zhangsan@qq.com 或者 lisi_2024@163.com，备用wangsi@gmall.com ，请别发错'
# emails=re.findall(r'[\w.]+@[\w.]+\.\w+',text2)
# print('原文',text2)
# print(f'找到之后的{emails}')
# for p in emails:
#     print(p)


#
#
#
# import re
# text = """
# 工单ORD2024001：客户张三 13812345678 反馈手机¥2999屏幕碎裂，联系邮箱 zhangsan@qq.com
# 工单ORD2024002：客户李四 15998765432 投诉耳机¥199音质差，备用邮箱 lisi_2024@163.com
# 工单ORD2024003：客户王五 13611112222 咨询充电器¥66能否退货，邮箱 wang@gmail.com
# 工单ORD2024004：客户赵六 18800001111 报修电脑¥5999，邮箱 zhaoliu@126.com
# """
# phones=re.findall(r'\d{11}',text)
# print(phones)
# email=re.findall(r'[\w.]+@[\w]+\w\.',text)
# print(email)
# dong=re.findall(r'(1[3-9]\d{9}).*?(ORD+\d{7})',text,re.DOTALL)
# print(dong)
# phones=re.sub(r'(1[3-9]\d)\d{4}(\d{4})',r'\g<1>****\g<2>',text)
# print(phones)
import requests
from bs4 import BeautifulSoup
import csv
all_books=[]
for n in range(1,4):
    url=f'http://books.toscrape.com/catalogue/page-{n}.html'
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
             }
    respons=requests.get(url, headers=headers)
    respons.encoding='utf-8'
    soup=BeautifulSoup(respons.text, 'html.parser')
    books=soup.find_all('article',class_='product_pod')
    for book in books:
        title=book.h3.a['title']
        price=book.find('p', class_='price_color').text.replace('£','')
        stock=book.find('p', class_='instock availability').text.strip()
        all_books.append([title,price,stock])
with open('b.cs4', 'w' , newline='', encoding='utf-8-sig')as f:

    writer=csv.writer(f)
    writer.writerow(['标题','价格','zhuangtai'])
    writer.writerows(all_books)
print(f'共抓取{len(all_books)}本书')
print('打印前5本书')
