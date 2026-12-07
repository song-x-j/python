# from day21_session_login import do_login
#
# import random
# import time
# import requests
# UA_POOL = [                       # 多个真实浏览器的User-Agent，轮着用
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36",
#     "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36",
# ]
# PROXY_POOL = [                    # 免费代理（随时失效，逻辑对就行）
#     {"http": "http://8.219.97.248:80", "https": "http://8.219.97.248:80"},
#     {"http": "http://47.243.124.21:443", "https": "http://47.243.124.21:443"},
# ]
# def ultimate_get(url,session=None,retries=2):
#   headers={"User_Agent":random.choice(UA_POOL)}
#   requester=session if session else requests
#   for attempt in range(retries+1):
#       time.sleep(random.uniform(1,2))
#       for proxy in PROXY_POOL:
#           try:
#               rep=requester.get(url,headers=headers,proxies=proxy,timeout=8)
#               if rep.status_code==200:
#                   print(f"第{attempt+1}次成功--UA={headers['User-Agent'][:20]}")
#                   return rep
#               print(f"{rep.status_code},换代理")
#           except Exception as e:
#               print(f"{type(e).__name__}")
#             print(f'第{attempt+1}次失败')
#         print('全部失败')
#       return None
# if __name__=='__main__':
#
#
#
from day21_session_login import  do_login
from  day21_anti_full import  ultimate_get
import requests
def login_and_fetch(url, session=None):
    if session is None:
        session=requests.Session()
        print('已新建')
    do_login(session)
    print('登陆完成,已带session')
    resp=ultimate_get(url,session=session)
    if resp:
        print("请求失败")
    return  None
if __name__=="__main__":
    print('*'*40)
    resp=login_and_fetch('https://httpbin.org/cookies')
    if resp:
        print(f"{resp.json()['cookies']}")
