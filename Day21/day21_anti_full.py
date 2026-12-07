# ========== Day21 爬虫案例3：反爬对抗·终极组合（+自动化登录原理） ==========
# 教材对应：《Python3网络爬虫开发实战》全书核心——把Day17~Day21学过的反爬手段串起来
# 目的：写出一个"打不死"的请求函数（UA池+代理池+延时+重试+登录态），
#       并搞懂真实项目里的"自动化登录"是什么（Selenium原理）
# 当日验收标准：函数能跑通一次真实请求，看懂Selenium原理讲解

import random                     # 随机模块（随机UA、随机延时）
import time                       # 时间模块（延时用）
import requests                   # 请求库

# ---- 第1步：UA池（Day19学的：伪装浏览器身份） ----
UA_POOL = [                       # 多个真实浏览器的User-Agent，轮着用
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36",
]

# ---- 第2步：代理池（Day20学的：换IP身份） ----
PROXY_POOL = [                    # 免费代理（随时失效，逻辑对就行）
    {"http": "http://8.219.97.248:80", "https": "http://8.219.97.248:80"},
    {"http": "http://47.243.124.21:443", "https": "http://47.243.124.21:443"},
]

# ---- 第3步：终极请求函数（把5层反爬手段叠一起） ----
def ultimate_get(url, session=None, retries=2):
    """终极请求：随机UA + 随机延时 + 代理自动切换 + 重试 + 登录态
       返回：响应对象（或None）"""
    # 3.1 随机UA（每次请求换一个浏览器身份）
    headers = {"User-Agent": random.choice(UA_POOL)}   # 从UA池随机挑一个
    # 3.2 登录态：传了session就用（Day21案例2学的：自动带Cookie）
    requester=session if session else requests      # 有session用session，没有用requests

    for attempt in range(retries + 1):                 # 总共试 retries+1 次
        # 3.3 随机延时（Day19学的：像人一样停顿，防频率检测）
        time.sleep(random.uniform(1, 2))               # 睡1~2秒随机时间
        # 3.4 逐个代理试（Day20学的：坏了自动换）
        for proxy in PROXY_POOL:
            try:
                resp = requester.get(url, headers=headers,
                                     proxies=proxy, timeout=8)   # 挂代理请求
                if resp.status_code == 200:                    # 200才算成功
                    print(f"   ✅ 第{attempt+1}次成功（UA:{headers['User-Agent'][:20]}...）")
                    return resp                          # 成功就返回
                print(f"   ❌ 状态码{resp.status_code}，换代理")
            except Exception as e:                       # 异常（代理挂了/超时）
                print(f"   ❌ 异常({type(e).__name__})，换代理")
        print(f"   ⚠️ 第{attempt+1}轮全失败，重试中...")    # 一轮代理全挂，重试下一轮
    print("   🚫 全部失败")
    return None                                          # 全失败返回None

# ---- 第4步：主程序 ----
if __name__ == "__main__":
    print("🕷️ 终极请求函数测试（访问httpbin.org/ip，看出口IP）...")
    resp = ultimate_get("https://httpbin.org/ip")        # 调用终极函数
    if resp:
        print(f"出口IP: {resp.json()['origin']}")         # 打印出口IP

    # 4.1 自动化登录原理（Day21重点知识，读懂即达标）
    print("\n" + "="*50)
    print("🧠 自动化登录 & 验证码应对 全景知识（今天要理解的部分）")
    print("="*50)
    print("""【1】Selenium 是什么？
   - 一个"遥控浏览器的库"：它打开一个真实的Chrome窗口，
     像人一样点按钮、填表单、翻页——网站完全分辨不出你是程序。
   - 对比requests：requests是"发裸HTTP请求"（没有浏览器壳），
     遇到JavaScript渲染、滑块验证码就废了；Selenium有真浏览器，全部能过。
   - 代价：慢（每次开真浏览器）、耗内存——所以requests能爬的不用Selenium。

【2】验证码应对三招（按成本从低到高）：
   ① 简单数字验证码 → OCR识别（今天的模板匹配就是入门，工业级用pytesseract）
   ② 复杂/滑块/点选验证码 → 付费打码平台（真人帮你点，几分钱一次）
   ③ 少量请求 + 频率正常 → 根本遇不到验证码（延时+UA+代理就是预防）

【3】Day17~21 反爬技术地图（你的武器库）：
   Day19 四件套  → 伪装"你是谁"（UA/Cookie/延时）
   Day20 代理池  → 伪装"你从哪来"（IP随机换）
   Day21 Session → 伪装"你登录过"（带身份访问）
   Day21 验证码  → 最后一道坎（OCR/打码/人工）
   四层叠起来 = 反爬对抗的完整形态，就是你Day38项目的战斗力。
""")
