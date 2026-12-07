# ========== Day21 主线案例1：生成验证码图片（自己造题自己答） ==========
# 教材对应：《Python3网络爬虫开发实战》验证码章节 + 《利用Python进行数据分析》数据处理思想
# 目的：理解"验证码是什么、为什么网站用它拦爬虫"——先亲手造一个，后面才好识别它
# 当日验收标准：跑完生成一张验证码图片，打印出答案，能肉眼对上

import random                       # 随机模块（生成随机数字、随机位置）
from PIL import Image, ImageDraw, ImageFont   # Pillow：图像处理库（画图用）

# ---- 第1步：确定画布尺寸和字体 ----
WIDTH, HEIGHT = 120, 40              # 验证码图片大小：宽120像素、高40像素
NUM_COUNT = 4                        # 验证码里放几个数字：4个

# 找到电脑里的中文字体文件（Arial是Windows自带的），用来画数字
FONT_PATH = r"C:\Windows\Fonts\Arial.ttf"      # 字体文件路径（Windows系统自带）
FONT_SIZE = 30                                  # 字体大小：30像素

# ---- 第2步：核心函数——生成一张验证码 ----
def generate_captcha():
    """生成一张4位数字验证码，返回 (答案字符串, 图片对象)"""
    # 2.1 创建一张白色背景图（RGB三通道，全白）
    img = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))   # 120x40的白色画布
    draw = ImageDraw.Draw(img)                       # 创建画笔（画线、画字都用它）

    # 2.2 随机生成4位数字（0~9之间随机取4次，可重复）
    answer = ""                                      # 答案字符串（初始为空）
    for _ in range(NUM_COUNT):                       # 循环4次
        answer += str(random.randint(0, 9))          # 每次拼一个随机数字字符，如 "4831"

    # 2.3 画干扰线（让机器不好认）——注意：故意用浅灰色，便于后面预处理滤掉
    for _ in range(random.randint(3, 5)):            # 画3~5条随机线
        x1 = random.randint(0, WIDTH)                # 起点x坐标（随机）
        y1 = random.randint(0, HEIGHT)               # 起点y坐标（随机）
        x2 = random.randint(0, WIDTH)                # 终点x坐标（随机）
        y2 = random.randint(0, HEIGHT)               # 终点y坐标（随机）
        color = (random.randint(180, 220), random.randint(180,220), random.randint(180,220))  # 浅灰色
        draw.line([(x1, y1), (x2, y2)], fill=color, width=1)   # 画这条线

    # 2.4 画4个数字（深色、位置带随机偏移，模拟真实验证码的"歪歪扭扭"）
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)  # 加载字体（Arial 30号）
    step = WIDTH // NUM_COUNT                        # 每个数字占的宽度 = 120÷4 = 30
    for i, ch in enumerate(answer):                  # 逐个数字画（i=第几个，ch=数字字符）
        x = i * step + random.randint(2, 8)          # 数字x位置：固定起点+随机偏移（歪一点）
        y = random.randint(0, 6)                     # 数字y位置：随机上下浮动
        draw.text((x, y), ch, fill=(0, 0, 0), font=font)   # 画深色数字（几乎黑色）

    return answer, img                              # 返回：答案字符串 + 图片对象

# ---- 第3步：主程序（直接运行时执行） ----
if __name__ == "__main__":                          # 只有直接运行本文件才执行下面
    for round_num in range(3):                      # 生成3张，看效果
        answer, img = generate_captcha()            # 调用生成函数
        path = f"captcha_{round_num+1}.png"         # 文件名：captcha_1.png 等
        img.save(path)                              # 保存成图片文件
        print(f"第{round_num+1}张：答案是 {answer}，已保存为 {path}")
        print(f"   👉 打开 D:\\pythonProject\\Day21\\{path} 看看，数字能肉眼认出来吗？")
