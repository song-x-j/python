# ========== Day20 爬虫案例1：配置代理 IP 访问（"换个身份出门"） ==========
# 教材对应：《Python3网络爬虫开发实战》代理章节
# 目的：爬多了被 403/封 IP？用代理 IP 换一个出口，让网站以为是不同的人访问
# 注意：免费代理不稳定（可能连不上），本案例用 httpbin.org 验证出口IP，仅学习用

import requests                      # 请求库

# 1️⃣ 先看看"不挂代理"时的出口 IP（也就是你真实IP）
resp = requests.get("https://httpbin.org/ip", timeout=10)   # httpbin 是测试接口
print("无代理出口IP:", resp.json()["origin"])               # 显示你的真实公网IP

# 2️⃣ 配置代理：proxies 参数告诉 requests "走这个代理出去"
#    代理格式："http://IP:端口"（http和https各配一个）
proxy = {
    "http": "http://114.112.125.51:808",    # 示例免费代理（网上搜"免费代理IP"可换）
    "https": "http://114.112.125.51:808",
}

print("\n🕷️ 尝试通过代理访问...")
try:
    resp2 = requests.get("https://httpbin.org/ip", proxies=proxy, timeout=5)
    # proxies=proxy 让请求走代理；timeout=5 代理不稳最多等5秒
    print("代理出口IP:", resp2.json()["origin"])
    # 如果显示的和"无代理"不同 → 代理生效了！
except Exception as e:               # 代理经常连不上，必须异常兜底
    print("代理失败（免费代理常见）:", e)
    print("💡 提示：去 https://www.zdaye.com/ 或搜'免费代理IP'找新的，换进来再试")

# 3️⃣ 关键知识点：代理的意义
#    - 同一个真实IP 高频访问 → 被网站识别 → 封IP(403)
#    - 挂代理 = 让网站以为你是 代理IP 所在地的人 → 换着IP访问 → 爬不封
#    - 场景：Day29 全站爬取、反爬严格站点

# 合规提醒：爬虫要遵守 robots 协议与网站规则（Day30 会系统讲），代理只用于正常访问
