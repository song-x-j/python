import re
text = """
订单号：20261018
商品价格：￥45.50，原价￥89.00
客服邮箱：service@shop.com
官网：https://www.shop.com/goods/123
日期：2026-10-18 16:30
"""
nums=re.findall(r'\d+',text)
print('数字',nums)
emails=re.findall(r'[\w]+@[\w]+\w\.]',text)
urls=re.findall(r'https?.//\S+',text)
print('网址',urls)
prices=re.findall(r"'￥'(\d+\.\d{2})}",text)
print(prices)
raw = "书名：<b>Python编程</b>\n\t价格：￥59.9\n\n\t\t（包邮）"
a=re.sub(r'<[^>]+>',"",text)
print(a)
clean2=re.sub(r'\s+'," ",text)
line = "余华 / 南海出版公司,1998-7| 18.80元"
parts=re.split(r'\s*[/,|]\s*',line)
