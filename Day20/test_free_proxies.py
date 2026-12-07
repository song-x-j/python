# ========== 临时工具：实测免费代理（第四轮） ==========
# 来源：用户截图（free-proxy-list类网站）2026/10/26
# 用法：跑完把打印的"可用代理"填进 day20_proxy_retry.py 的 PROXIES
# 说明：截图里的 socks4/5 代理（71.125.11.227、89.103.184.110、123.234.230.45）
#       和端口被水印挡住的（6.125.6.149）已剔除——socks需要pysocks库，requests不支持

import requests                      # 请求库

# 候选代理列表（从截图提取的 22 个 HTTP/HTTPS 代理）
candidates = [
    "116.228.55.217:8000", "186.238.51.149:8000", "221.195.42.195:8000",
    "218.108.170.163:80", "41.191.27.44:8080", "94.154.27.13:8080",
    "190.204.2.83:8000", "124.216.18.225:8000", "221.228.140.218:8000",
    "111.92.181.30:8080", "182.110.131.127:8080", "218.203.214.106:80",
    "196.41.90.48:8080", "189.118.71.20:8080", "211.155.111.49:80",
    "62.201.207.2:8080", "62.82.84.1:8080", "94.228.204.10:8010",
    "85.135.52.30:80", "60.190.138.90:3128", "89.255.147.83:8080",
    "82.99.250.36:8080",
]

def check_proxy(proxy_str, test_url="https://httpbin.org/ip", timeout=6):
    """校验单个代理：能返回200就用，连不上返回None"""
    proxies = {
        "http": f"http://{proxy_str}",
        "https": f"http://{proxy_str}",
    }
    try:
        resp = requests.get(test_url, proxies=proxies, timeout=timeout)
        if resp.status_code == 200:
            return proxy_str          # 可用
    except Exception:
        pass
    return None                       # 不可用

print("🕷️ 逐个实测免费代理（每个最多等6秒）...")
usable = []                           # 可用代理池
for p in candidates:
    result = check_proxy(p)
    if result:
        usable.append(result)
        print(f"  ✅ {p} 可用")
    else:
        print(f"  ❌ {p} 不可用")

print(f"\n📊 实测可用代理：{usable}")
