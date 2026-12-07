# ========== Day21 爬虫案例1：验证码在登录流程里的完整角色 ==========
# 教材对应：《Python3网络爬虫开发实战》"登录与验证码"章节
# 目的：体验爬虫遇到验证码时的完整流程——拿图→人工识别→回填表单→登录
#       用本地模拟登录演示（不依赖真实网站，流程100%真实）
# 当日验收标准：跑完能成功"登录"一次，体验验证码在流程里的位置

from day21_captcha_gen import generate_captcha   # 复用案例1：生成验证码

# ---- 第1步：模拟"网站登录接口" ----
# 真实网站的登录流程：你提交表单(账号+密码+验证码) → 服务器核对 → 返回结果
# 这里用本地函数模拟服务器：账号密码固定，验证码图片答案由生成时记住
def fake_login_server(username, password, captcha_answer, user_input):
    a=3
    while True:

        """模拟服务器校验：账号密码对 + 验证码答对 = 登录成功"""
        if user_input != captcha_answer:
            return "验证码错误，请重试"
        if username == "chen" and password == "2026":   # 账号密码（模拟）
            return "✅ 登录成功！欢迎回来，陈同学"
        return "❌ 账号或密码错误"

# ---- 第2步：主程序——完整登录流程（爬虫会遇到验证码的真实体验） ----
if __name__ == "__main__":
    print("=== 模拟登录：请按提示操作 ===")
    chances=3
    ok=False
    while True:
    # 2.1 服务器下发一张验证码（爬虫里等价于 requests.get(验证码URL) 拿到的图片）
        answer, img = generate_captcha()            # 生成验证码（服务器自己记住答案）
        img.save("login_captcha.png")               # 保存图片（爬虫里存到本地）
        print("📷 验证码已生成并保存：D:\\pythonProject\\Day21\\login_captcha.png")
        print("   请【打开这张图片】，用肉眼识别上面的4位数字")   # 人工识别步骤

# 2.2 用户输入识别结果（爬虫里等价于 input() 等你人工看图填答案）

        user_input = input("请输入验证码图片上的4位数字: ")   # 等待你输入
        if user_input==answer:
            ok=True
            break
        chances-=1
        if chances==0:

            ok=False
            print('没有机hui')
            break


    # 2.3 提交表单（账号+密码+验证码），服务器校验（爬虫里等价于 requests.post(表单)）
    if ok:
        username = input("请输入账号（测试用固定账号 chen）: ")
        password = input("请输入密码（测试用固定密码 2026）: ")
        result = fake_login_server(username, password, answer, user_input)   # 调用"服务器"
        print(result)                               # 打印登录结果

        # 2.4 讲解：真实爬虫里这段怎么自动化
        print("\n💡 这段流程对应真实爬虫的三步：")
        print("   1. 拿验证码:  resp = requests.get(验证码URL); resp.content 存成图片")
        print("   2. 识别验证码: 要么人工看图，要么OCR(案例3)，要么付费打码平台")
        print("   3. 提交表单:  requests.post(登录URL, data={'验证码': 识别结果, ...})")
        print("   ——你刚才做的，就是爬虫登录要跨过的最后一道坎")
