import requests
from bs4 import BeautifulSoup
import csv
all_books=[]
for n in    range(1,4):
    url=f'http://books.toscrape.com/catalogue/page-{n}.html'
    print(f'正在爬第{n}:{url}')
    headers= {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    response=requests.get(url,headers=headers)
    response.encoding='utf-8'
    print()
    soup=BeautifulSoup(response.text,'html.parser')
    books=soup.find_all('article',class_='product_pod')
    for book in books:
        title=book.h3.a['title']
        price=book.find('p',class_='price_color').text.replace('£','')
        all_books.append([title,price])
print(f'已抓取{len(all_books)}本书\n')
with open('book4.csv','w',newline='',encoding='utf-8-sig')as f:
    writer=csv.writer(f)
    writer.writerow(['书名','价格'])
    writer.writerows(all_books)
print(f'已保存{len(all_books)}在book4.csv')
all_quotes=[]
for i in range(1,4):
    url=f'http://quotes.toscrape.com/page/{n}/'
    print(f'正在爬取{n}页:{url}')
    headers= {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    response=requests.get(url,headers=headers)
    response.encoding='utf-8'
    print(response.status_code)
    soup=BeautifulSoup(response.text,'html.parser')
    quotes=soup.find_all('span',class_='text')
    authors=soup.find_all('small',class_='author')
    for q,a in zip(quotes,authors):
        all_quotes.append([q.text,a.text])
    print(f'一共打印了{len(all_quotes)}条名言')
with open('111.csv','w',newline='',encoding='utf-8')as f:
    writer=csv.writer(f)
    writer.writerows(['名言，作者'])
    writer.writerows(all_quotes)
print('已保存在111.csv')
print('-'*60)



def crawl_books(start_page,end_page):
    restult=[]
    for n in range(start_page,end_page+1):


        url=f"http://books.toscrape.com/catalogue/page-{n}.html"
        headers= {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response=requests.get(url)
        response.encoding='utf-8'
        soup=BeautifulSoup(response.text,'html.parser')
        books=soup.find_all('article',class_='product_pod')
        for book in books:
            title=book.h3.a['title']
            price=soup.find('p',class_='price_color').text
            restult.append([title,price])
    return restult
data=crawl_books(5,7)
for row in data[:3]:
    print(f"{row[0][:30]}...'{row[1]}")





