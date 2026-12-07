# ========== Day21 主线案例3：极简OCR识别器（模板匹配法） ==========
# 目的：用"模板匹配"实现最简单的数字识别——这就是OCR（光学字符识别）的入门原理
#       先造标准模板0~9，再把验证码里切出的数字和每个模板比对，最像的就是答案
# 当日验收标准：批量识别20张验证码，打印准确率（正常应90%以上）

import numpy as np                            # 数值计算库（像素数组操作）
from PIL import Image, ImageDraw, ImageFont   # 图像库
from day21_captcha_gen import generate_captcha, FONT_PATH, FONT_SIZE   # 复用案例1
from day21_captcha_preprocess import preprocess   # 复用案例2的预处理（同目录import）

TMPL_W, TMPL_H = 20, 30                       # 模板和数字统一缩放到 20x30（归一化尺寸）

# ---- 第1步：造标准模板（用同一种字体把 0~9 各画一张，切成单数字） ----
def build_templates():
    """渲染数字0~9作为标准模板，返回 {数字字符: 归一化黑白数组}"""
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)   # 和验证码用同款字体（关键！）
    templates = {}                            # 字典：键=数字字符，值=该数字的模板数组
    for digit in "0123456789":                # 遍历10个数字
        img = Image.new("L", (30, 40), 255)   # 白底小画布（灰度）
        draw = ImageDraw.Draw(img)            # 画笔
        draw.text((2, 2), digit, fill=0, font=font)   # 画深色数字（fill=0即纯黑）
        arr = np.array(img) < 128             # 二值化：True=笔画黑色
        # 找到这个数字的实际边界（裁掉多余白边）
        rows = np.where(arr.any(axis=1))[0]   # 有笔画的行的下标axis=1是行
        cols = np.where(arr.any(axis=0))[0]   # 有笔画的列的下标axis=0是列
        if len(rows) == 0:                    # 防意外：万一空图就跳过
            continue
        cropped = arr[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]   # 裁剪出数字本体
        templates[digit] = normalize(cropped) # 归一化后存入字典
    return templates                          # 返回10个模板

# ---- 第2步：归一化函数（把任意大小的数字图缩放到统一20x30） ----
def normalize(digit_arr):
    """把数字的黑白数组放大/缩小到 20x30 的统一尺寸（OCR标准做法）"""
    # 把True(笔画)翻转成白像素再缩放：True笔画→0黑，False背景→255白，PIL才能正确resize
    pil_img = Image.fromarray((~digit_arr).astype(np.uint8) * 255)
    pil_img = pil_img.resize((TMPL_W, TMPL_H))       # 缩放到20x30（PIL自动插值）
    arr = np.array(pil_img)                     # 转回数组
    return arr < 128                            # 再二值化（白255→False背景，黑0→True笔画）

# ---- 第3步：匹配函数（待识别数字 vs 10个模板，算重合率） ----
def match_digit(digit_arr, templates):
    """识别一个数字：和10个模板逐个比"笔画重合比例"，最高的就是答案"""
    d = normalize(digit_arr)                    # 待识别数字先归一化
    best_digit, best_score = "?", 0.0           # 初始化：最佳数字和最高分
    for digit, tmpl in templates.items():       # 遍历10个模板
        overlap = (d & tmpl).sum()              # 两图都是笔画的位置数量（AND运算）  &两边都是才是True
        total = max(d.sum(), tmpl.sum(), 1)     # 笔画总数（防除0，最小取1）
        score = overlap / total                 # 重合率：0~1之间，1=一模一样
        if score > best_score:                  # 比当前最高还高就换
            best_score = score
            best_digit = digit
    return best_digit, best_score               # 返回(识别结果, 置信度)

# ---- 第4步：识别一整张验证码 ----
def recognize(img, templates):
    """识别整张验证码图片，返回识别出的4位数字字符串"""
    digits, _ = preprocess(img)                 # 先预处理（切出4个数字）
    result = ""                                 # 结果字符串
    for digit_arr, _ in digits:                 # 逐个数字识别
        ch, score = match_digit(digit_arr, templates)   # 匹配
        result += ch                            # 拼到结果里
    return result                               # 如 "4831"

# ---- 第5步：主程序（批量测试准确率） ----
if __name__ == "__main__":
    print("🔧 正在制作0~9标准模板...")
    templates = build_templates()               # 造模板
    print(f"✅ 模板就绪：{sorted(templates.keys())}")

    total = 50                                  # 测试20张
    correct = 0                                 # 识别正确的张数
    for i in range(total):                      # 循环20次
        answer, img = generate_captcha()        # 造一张（答案已知）
        result = recognize(img, templates)      # 识别
        ok = "✅" if result == answer else "❌"   # 对比答案
        if result == answer:
            correct += 1                        # 正确就+1
        print(f"第{i+1:2d}张：答案是{answer}，识别为{result} {ok}")
    print(f"\n📊 准确率：{correct}/{total} = {correct/total*100:.0f}%")
    print("（提示：如果低于90%，多为'8/6'、'9/0'这类相似数字认混——这是OCR的经典难题）")
