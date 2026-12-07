# # ========== Day20 爬虫案例3：批量校验代理可用性，筛选可用代理池 ==========
# # 教材对应：《Python3网络爬虫开发实战》代理章节
# # 目的：免费代理 90% 是坏的——跑之前先"体检"一遍，只留能用的，爬虫才稳
# # 思路：拿一个代理列表 → 逐个测试连通性 → 收集能用的（代理池）
#
# import requests                      # 请求库
# import time                          # 延时
#
# # 1️⃣ 候选代理列表（网上免费代理站点找来的，格式：IP:端口）
# candidates = [
#     "114.112.125.51:808",            # 候选1
#     "60.205.203.161:808",            # 候选2
#     "186.238.51.149:8000",             # 候选3
#     "218.108.170.163:80",            # 候选4
#     "116.228.55.217:8000",             # 候选5
# ]
#
# def check_proxy(proxy_str, test_url="https://httpbin.org/ip", timeout=5):
#     """校验单个代理：
#        用这个代理请求测试网址，能返回200就说明可用
#     """
#     proxies = {                      # 组装成 requests 需要的格式
#         "http": f"http://{proxy_str}",
#         "https": f"http://{proxy_str}",
#     }
#     try:
#         resp = requests.get(test_url, proxies=proxies, timeout=timeout)
#         if resp.status_code == 200:  # 返回200 = 代理能用
#             return proxy_str         # 可用就返回这个代理
#     except Exception:                # 连不上/超时 = 不可用
#         pass
#     return None                      # 不可用返回None
#
# # 2️⃣ 批量体检：逐个测试，收集可用代理池
# print("🕷️ 开始批量校验候选代理...")
# usable_pool = []                     # 可用代理池（空列表，装体检通过的）
# for p in candidates:                 # 遍历每个候选
#     time.sleep(0.3)                  # 小延时，别测太快（礼貌+防封）
#     result = check_proxy(p)          # 调校验函数
#     if result:                       # 返回了代理字符串=可用
#         usable_pool.append(result)   # 收进代理池
#         print(f"  ✅ {p} 可用")
#     else:
#         print(f"  ❌ {p} 不可用")
#
# # 3️⃣ 输出体检结果
# print(f"\n📊 可用代理池：{usable_pool}")
# if usable_pool:
#     print(f"可用率：{len(usable_pool)}/{len(candidates)}")
#     print("💡 实战用法：把这个池子传给 day20_proxy_retry.py 的 PROXIES，爬虫就有后路了")
# else:
#     print("免费代理全挂了很正常——真实项目用付费代理池（如快代理、芝麻代理）")
import requests
from bs4 import BeautifulSoup
s=requests.Session()
# ========== 完整请求头模板（Chrome 浏览器级别的伪装） ==========
# 用法：填好 Cookie 后，requests.get(url, headers=headers) 直接带
headers = {
    
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    
    "Accept-Language": "zh-CN,zh;q=0.9",

    "Accept-Encoding": "gzip, deflate, br",
 
    "Connection": "keep-alive",
  
    "Referer": "https://www.douban.com/",
   
    "Upgrade-Insecure-Requests": "1",
  
    "Sec-Fetch-Dest": "document",        
    "Sec-Fetch-Mode": "navigate",         
    "Sec-Fetch-Site": "same-site",         
    "Sec-Fetch-User": "?1",                
    "Cookie": 'bid=8olpIC01Mi0; ll="118220"; _vwo_uuid_v2=D27F60A23B44CBEA27F2E5F0BDC38C04D|9809d03678a70252bbc48abca2ab31f8; _pk_id.100001.3ac3=71c12060d4838033.1792046223.; viewed="1007305"; _ga=GA1.1.1405098879.1792570278; _ga_Y4GN1R87RG=GS2.1.s1792570278$o1$g1$t1792570401$j60$l0$h0; _pk_ref.100001.3ac3=%5B%22%22%2C%22%22%2C1793002232%2C%22https%3A%2F%2Fcn.bing.com%2F%22%5D; _pk_ses.100001.3ac3=1; __utma=30149280.938160848.1791440742.1792570424.1793002232.11; __utmc=30149280; __utmz=30149280.1793002232.11.5.utmcsr=cn.bing.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utmt_douban=1; __utmb=30149280.1.10.1793002232; __utma=81379588.1074345892.1792046223.1792570424.1793002232.7; __utmc=81379588; __utmz=81379588.1793002232.7.4.utmcsr=cn.bing.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utmt=1; __utmb=81379588.1.10.1793002232; ap_v=0,6.0',
}


url='https://book.douban.com/top250'
response=s.get(url,timeout=10,headers=headers)
soup=BeautifulSoup(response.text,'html.parser')
print(response.status_code)
books=soup.find_all('tr',class_='item')
import sqlite3
conn=sqlite3.connect(r'D:\pythonProject\Day20\豆瓣.db')
cur=conn.cursor()
cur.execute('drop table if exists  books')
cur.execute("create table if not exists  books(title text,score real)")
for book in books:
    title=book.select_one('a[title]')['title']
    score=float(book.find("span",class_='rating_nums').text)
    cur.execute('INSERT INTO  books VALUES(?,?)',(title,score))
    print('已插入:', title, score)          # 循环里打印进度（取代原来的fetchall）
conn.commit()
cur.execute('SELECT * FROM books')           # 全部插完再查
rows=cur.fetchall()
print(f'共 {len(rows)} 本')
for r in rows:
    print(r)