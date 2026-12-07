# ========== Day21 主线案例2：验证码图像预处理（OCR的第一步） ==========
# 目的：机器不认识图片，只认数字——先把彩色验证码转成"纯黑白、单个数字"
#       这一步叫预处理，是《利用Python进行数据分析》"数据清洗"思想在图像上的应用
# 当日验收标准：跑完输出4个数字区域的位置，并保存4张切割后的数字小图

import numpy as np                 # 数值计算库（把图片变成数组，方便按像素统计）
from PIL import Image              # 图像库
from day21_captcha_gen import generate_captcha   # 复用案例1的生成函数（同目录可直接import）

# ---- 第1步：核心函数——预处理一张验证码 ----
def preprocess(img):
    """把彩色验证码 → 灰度 → 二值化 → 分割出4个数字区域
       返回：[(数字裁剪后的黑白数组, 左边界x), ...] 共4个"""
    # 1.1 转灰度：彩色(255,255,255)变成黑白灰(0~255)单通道
    gray = img.convert("L")                       # L = 亮度模式，每个像素一个0~255的值
    # 1.2 转成numpy数组，方便按行/列统计（形状= 高x宽）
    arr = np.array(gray)                          # 形状 (40, 120)，值0~255

    # 1.3 二值化：比128暗的像素(数字/深线)变"黑"(True)，亮像素(背景)变"白"(False)
    #     这一行的意思是：arr < 128 会生成一个"真假"数组，True=数字笔画
    binary = arr < 128

    # 1.4 按列统计"黑像素个数"：每一列有多少个True
    col_sums = binary.sum(axis=0)                 # 结果是一个长度120的数组（每列黑点数）

    # 1.5 找到"有内容"的列，再把连续的列聚成一块=一个数字
    blocks = []                                   # 存每个数字的[起点, 终点]
    in_block = False                              # 标记：现在是不是在一个数字块里
    for x in range(len(col_sums)):                # 从左到右扫每一列
        if col_sums[x] > 0:                       # 这一列有黑像素 = 是数字的一部分
            if not in_block:                      # 如果之前没在块里 → 新块开始
                start_x = x                       # 记录块的起点
                in_block = True
        else:                                     # 这一列全白 = 数字之间/边缘的空隙
            if in_block:                          # 如果刚才在块里 → 块结束了
                blocks.append((start_x, x - 1))   # 记录块的终点（x-1是最后有字的列）
                in_block = False
    if in_block:                                  # 循环结束还开着块（数      字顶到最右）就补收尾
        blocks.append((start_x, len(col_sums) - 1))

    # 1.6 按块裁剪，把每个数字单独切出来（列切了还要行切：裁掉数字上下的空白）
    digits = []                                   # 存4个数字的"黑白数组"
    for start, end in blocks:                     # 遍历每个块
        block = binary[:, start:end + 1]          # 先按列切出这个数字区域
        rows = np.where(block.any(axis=1))[0]     # 找"有笔画的行的下标"（数字上下边界）
        if len(rows) == 0:                        # 防意外：块里没内容就跳过
            continue
        digit_arr = block[rows[0]:rows[-1] + 1, :] # 再按行裁剪：只留数字本体（去上下空白）
        digits.append((digit_arr, start))         # 存：裁剪后的数字数组 + 它在原图的x位置

    return digits, blocks                         # 返回：数字数组列表 + 块位置列表

# ---- 第2步：主程序（直接运行时执行） ----
if __name__ == "__main__":
    answer, img = generate_captcha()              # 造一张验证码（答案只有我们自己知道）
    print(f"验证码答案：{answer}")                 # 打印答案，用来对照识别结果

    digits, blocks = preprocess(img)              # 调用预处理函数
    print(f"找到 {len(blocks)} 个数字块，位置(左,右)分别是：")
    for (start, end) in blocks:                   # 打印每个数字的位置
        print(f"   列 {start} ~ {end}")

    # 保存4张切割后的数字小图，肉眼验证切割对不对
    for i, (digit_arr, start) in enumerate(digits):    # i=第几个数字
        h, w = digit_arr.shape                    # 取这个数字的高度、宽度
        white_img = np.full((h, w), 255, dtype=np.uint8)   # 造一张全白背景（255=白）
        white_img[digit_arr] = 0                  # 把"黑(True)"的位置涂成0（纯黑）
        Image.fromarray(white_img).save(f"digit_{i+1}.png")   # 转回图片保存
        print(f"   ✅ 数字{i+1} 已保存为 digit_{i+1}.png（共{len(blocks)}个）")
