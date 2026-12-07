# import requests
# from bs4 import BeautifulSoup
# import json
# url="https://quotes.toscrape.com/"
# headers=   { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
# }
# response=requests.get(url,headers=headers)
# soup=BeautifulSoup(response.text,'html.parser')
# quotes=soup.find_all('div',class_='quote')
# results=[]
# for q in quotes:
#     author=q.find('small',class_='author').text
#     texts=q.find('span',class_='text'
#                                ).text
#     tags=[t.text for t in q.find_all('a',class_='tags')]
#     item={'内容':texts,
#           "作者":author,
#           '标签':tags}
#     results.append(item)
# with open('s.json' ,'w',encoding='utf-8')as f:
#     json.dump(results,f,ensure_ascii=False,indent=2)
# print(f'一共{len(results)}条名言'
#       )
# try:
#     num=int('abc')
#     print('尝试转换,数字是',num)
#
# except Exception as e:
#     print('捕捉的错误',e)
# print('程序继续进行\n')
#
# try:
#     a=int(input('输入一个被除数：'))
#     b=int(input('请输入除数：'))
#     print(a/b)
# except  ZeroDivisionError:
#     print('除数不能等于0')
# print('\n')
# import requests
# url = "https://movie.douban.com/top250"
# # 定义请求头，伪装成浏览器，避免被反爬拦截
# headers = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
# }
# try:
#     resp=requests.get(url,headers=headers,timeout=5)
#     resp.raise_for_status()
#     resp.encoding='utf-8'
#     print('请求成功,状态码',resp.status_code)
# except Exception as err:
#     print('请求失败')
# try:
#     f=open('t.txt','w',encoding='utf-8')
#     f.write('测试内容')
# except  Exception as e:
#     print('文件都会出错',e)
# finally:
#     f.close()
#     print('文件已关闭'
#           )
import requests
from bs4 import BeautifulSoup

# url = 'https://movie.douban.com/top250'
# headers = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
# }
#
# try:
#     response = requests.get(url, headers=headers, timeout=10)
#     print(f"状态码：{response.status_code}")
#     print(f"页面前300字：{response.text[:300]}")
#
#     soup = BeautifulSoup(response.text, 'html.parser')
#     movie_list = soup.find_all('div', class_='item')
#     print(f"找到的电影数量：{len(movie_list)}")
#
# except Exception as e:
#     print(f"主页请求失败：{e}")

import os
import requests
from bs4 import BeautifulSoup

url = 'https://movie.douban.com/top250'
# 修复1：加Referer突破防盗链
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://movie.douban.com/top250"
}

os.makedirs('douban_movie_img', exist_ok=True)
success = 0
fail = 0

try:
    # 外层异常：保护主页整体请求
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')
    movie_list = soup.find_all('div', class_='item')

    for movie in movie_list:
        try:
            # 内层异常：保护单条电影的提取+下载
            title = movie.find('span', class_='title').get_text(strip=True)
            score = movie.find('span', class_='rating_num').get_text(strip=True)

            photo = movie.find('img')
            # 修复2：从img标签取地址，优先取高清data-src
            photo_url = photo.get('data-src') or photo.get('src')
            if not photo_url:
                raise Exception('海报链接为空')

            photo_res = requests.get(photo_url, headers=headers, timeout=8, stream=True)
            photo_res.raise_for_status()

            # 修复3：清洗文件名，去除非法字符
            safe_title = title.replace('/', '_').replace(':', '_').replace('?', '_')
            save_path = os.path.join('douban_movie_img', f"{safe_title}.jpg")

            with open(save_path, 'wb') as f:
                f.write(photo_res.content)

            print(f"【成功】{title} 评分：{score}")
            success += 1

        except Exception as e:
            print(f"【失败】{title} 原因：{e}")
            fail += 1

except Exception as e:
    print(f"主页访问失败：{e}")

print(f"\n==== 最终统计 ====")
print(f"总处理：{success + fail} 部")
print(f"成功下载：{success} 部")
print(f"失败：{fail} 部")
