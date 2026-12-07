from day21_captcha_gen import generate_captcha
def fake_login_server(username,password,captcha_answer,user_input):
    if user_input!=captcha_answer:
        return '验证码错误'
    if username=='chen' and password=='2026':
        return '欢迎回来'
    return '账号密码错误'
if __name__=='__main__':
    answer,img=generate_captcha()
    img.save('1.png')
    print('已保存')
    user_input=int(input('输入4位数字'))
    username=input("输入账号")
    password=input('请输入密码')
    result=fake_login_server(username,password,answer,user_input)
    print(result)