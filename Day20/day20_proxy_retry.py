# ========== Day20 爬虫案例2：代理失败自动切换重试（"这个号不行换下一个"） ==========
# 教材对应：《Python3网络爬虫开发实战》代理章节
# 目的：免费代理 90% 是坏的——写一个"坏了自动换"的函数，爬虫全程不中断
# 当日验收标准：触发 403/IP 封禁时，程序自动换 IP 重试，爬取不中断

import requests                      # 请求库
import time                          # 延时

# 1️⃣ 一个"代理池"：第1个是实测可用的，后面几个是候选（免费代理随时失效）
PROXIES = [
    {"http": "http://8.219.97.248:80", "https": "http://8.219.97.248:80"},    # ✅ 实测可用（新加坡）
    {"http": "http://47.243.124.21:443", "https": "http://47.243.124.21:443"}, # 候选（可能挂）
    {"http": "http://9.93.129.34:80", "https": "http://9.93.129.34:80"},       # 候选（可能挂）
]
# 💡 这些免费代理随时会失效，跑之前可以先去免费代理网站换新的填进来

def fetch_with_proxy(url, proxies_list, retries=3):
    """带代理+自动切换的请求函数：
       逐个尝试代理，失败（超时/连不上/403）就换下一个，试完 retries 个才放弃
    """
    for i, proxy in enumerate(proxies_list[:retries]):   # 只尝试前 retries 个代理
        try:
            print(f"  尝试第 {i+1} 个代理: {proxy['http'].split('//')[1]}")
            resp = requests.get(url, proxies=proxy, timeout=5)   # 挂代理请求，5秒超时
            if resp.status_code == 200:                          # 只有200才算成功
                print(f"  ✅ 代理{i+1} 成功，状态码 {resp.status_code}")
                return resp                                      # 成功就返回结果
            print(f"  ❌ 代理{i+1} 返回 {resp.status_code}，换下一个")
        except Exception as e:                                   # 超时/连不上等异常
            print(f"  ❌ 代理{i+1} 异常（{type(e).__name__}），换下一个")
    print(f"  🚫 全部代理都失败，URL: {url}")
    return None                                                  # 全失败返回None

# 2️⃣ 测试目标：httpbin.org/ip（会返回当前出口IP，能验证代理是否生效）
url = "https://httpbin.org/ip"

print("🕷️ 用自动切换代理访问：")
result = fetch_with_proxy(url, PROXIES, retries=3)   # 只调一行，函数内部自动换代理

if result:
    print("\n最终成功！出口IP:", result.json()["origin"])
else:
    print("\n（免费代理全挂了是正常的——真实项目里用付费代理池或自建代理）")

# 3️⃣ 顺便演示：遇到403自动换IP的完整套路（配合Day19四件套的升级版）
#    真实场景：豆瓣把你IP封了 → 自动换代理 → 重试 —— 这就是"爬取不中断"
time.sleep(1)                        # 演示间停一下
print("\n💡 实战组合思路：Session + 完整请求头 + 代理池 + 自动切换 = 反爬终极形态")
