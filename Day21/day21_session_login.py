# ========== Day21 爬虫案例2：Session 登录态管理（爬虫的"身份证"） ==========
# 教材对应：《Python3网络爬虫开发实战》"使用Session维持会话"章节
# 目的：登录成功后，爬虫怎么"记住"自己是已登录的——靠Session保管Cookie
#       真实效果用 httpbin.org 验证（免费公开测试站，能看到你带的Cookie）
# 当日验收标准：登录后带Cookie访问httpbin，能看到Cookie值；不登录看不到

import requests                       # 请求库

# ---- 第1步：模拟"登录成功，服务器发Cookie" ----
def do_login(session):
    """模拟登录：校验通过后，往Session里塞一张"登录凭证"(Cookie)
       真实爬虫里：requests.post(登录URL) 成功后，服务器返回的Cookie自动存进session"""
    session.cookies.set("session_id", "abc123456", domain="httpbin.org")   # 模拟服务器发的Cookie
    session.cookies.set("login_user", "chen", domain="httpbin.org")        # 模拟用户名Cookie
    print("✅ 模拟登录成功，服务器发来了2个Cookie，已存进Session")

# ---- 第2步：主程序 ----
if __name__ == "__main__":
    # 2.1 创建Session（它是个"口袋"，专门帮你保管Cookie）
    session = requests.Session()      # Session对象：多次请求之间自动带上Cookie
    print("▶ 登录前：Session里还没有Cookie")

    # 2.2 用Session"登录"（模拟：登录成功→Cookie进Session）
    do_login(session)                 # 调用登录函数

    # 2.3 验证1：用Session访问 httpbin.org/cookies（这个网址会把你带的Cookie回显出来）
    resp1 = session.get("https://httpbin.org/cookies", timeout=10)   # 带Session请求
    print(f"\n🆔 登录后，用Session访问 → 服务器看到的Cookie：")
    print(f"   {resp1.json()['cookies']}")   # 应该能看到 {'session_id': 'abc123456', ...}

    # 2.4 验证2：对比——不用Session，裸requests访问（Cookie就没了）
    resp2 = requests.get("https://httpbin.org/cookies", timeout=10)   # 不带Session请求
    print(f"\n🚫 不用Session（每次都是新请求）→ 服务器看到的Cookie：")
    print(f"   {resp2.json()['cookies']}")   # 应该是空字典 {}

    # 2.5 讲解：为什么Session是爬虫标配
    print("\n💡 核心区别：")
    print("   裸requests  = 每次都是陌生人，登录白搭")
    print("   Session     = 一个持续会话，第一次登录后，后面所有请求都自动带Cookie")
    print("   ——真实爬虫登录(豆瓣/知乎/招聘网站)全靠Session，这就是你Day38项目的关键")
