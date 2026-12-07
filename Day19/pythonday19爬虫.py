import requests,random,re,time,json
from  bs4 import BeautifulSoup
with open('config.json','r',encoding='utf-8')as f:
    config=json.load(f)
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}
cookies={

}
for item  in config['cookie'].split(';'):
    if '='in item:
        k,v=item.strip().split('=',1)
        cookies[k]=v
url=["https://book.douban.com/top250?start=0",
    "https://book.douban.com/top250?start=25",
    "https://book.douban.com/top250?start=50",
]
s=requests.Session()
s.headers.update(headers)
s.cookies.update(cookies)
to=time.time()
#方法一
for u in url:
    resp1=s.get(u,timeout=10)
    soup=BeautifulSoup(resp1.text,'html.parser')
    books=soup.find_all('tr',class_='item')
    print(f"{resp1.status_code}{len(books)}")
t1=time.time()
session_time=t1-to
print(f'耗时{session_time:.2f}')
t2=time.time()
for u2 in url:
    response=requests.get(u2,headers=headers,cookies=cookies,timeout=10)
    soup=BeautifulSoup(response.text,'html.parser')
    book=soup.find_all('tr',class_='item')
    print(f'状态码{response.status_code},{len(book)}')
t3=time.time()
requests_time=t3-t2
print('消耗时间为',requests_time)