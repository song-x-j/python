
import requests
import json
from bs4 import BeautifulSoup
try:
    url='https://quotes.toscrape.com/page/1/'
    headers=   { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    response=requests.get(url,headers=headers)
    soup=BeautifulSoup(response.text,'html.parser')
    quotes=soup.find_all('div',class_='quote')
    response.raise_for_status()
    response.encoding='utf-8'
    result=[]
    for index , q in enumerate(quotes,start=1):
        try:
            text=q.find('span',class_='text').text
            author=q.find('small',class_='author').text
            tags=[t.text for t in q.find_all('a',class_='tag')]
            item={'作者':author,
                  '内容':quotes,
                  '标签':tags}
            result.append(result
                          )
            print(f'第{index}条爬取成功')
        except Exception as e:
            print(f'第{index}条有问题')
            continue
    with open('quotes_page1.json','w',encoding='utf-8')as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        print(f'处理成功，{len(result)}条被保存起来')
except Exception as e:
    print('爬取失败')




