# -*- coding: utf-8 -*-
# Day21 作业1（类别1：图像处理综合）— 完整参考版
# 第1题：批量生成10张验证码，保存到 batch 文件夹
# 第2题：每张都预处理，打印找到了几个数字块（正常是4个）
# 技巧：第1题和第2题对的是"同一批10张"，所以合成一个循环，一张干两件事
import os                                        # 操作系统库：建文件夹用
from day21_captcha_gen import generate_captcha   # 复用案例1：造验证码（返回 答案,图片）
from day21_captcha_preprocess import preprocess  # 复用案例2：预处理（返回 数字数组,块位置）

# ---------- 第1题的第一步：建文件夹 ----------
os.makedirs(r"D:\pythonProject\Day21\batch", exist_ok=True)  # 建batch文件夹；已存在也不报错

# ---------- 10张循环：每张同时完成第1题(保存)和第2题(统计块数) ----------
for i in range(10):                              # i = 0,1,...,9 共10张
    answer, img = generate_captcha()             # 造一张验证码：answer=答案，img=图片对象

    # ===== 第1题：保存到 batch 文件夹 =====
    img.save(rf"D:\pythonProject\Day21\batch\batch_{i}.png")  # 存成 batch_0.png~batch_9.png

    # ===== 第2题：预处理 + 统计数字块 =====
    digits, blocks = preprocess(img)             # 预处理：digits=切出的数字，blocks=每块左右边界
    n = len(blocks)                              # 块数 = 位置列表的长度（正常4）

    # ===== 打印结果 =====
    if n == 4:                                   # 正常情况：4个数字
        print(f"第{i+1:2d}张：答案={answer}，找到 {n} 个数字块 ✅")
    else:                                        # 异常情况：数字粘连会合成一块 → 少于4
        print(f"第{i+1:2d}张：答案={answer}，找到 {n} 个数字块 ⚠️ 不是4个（想想为什么）")

# 跑完看输出：如果全是"4个 ✅"说明切割一切正常；
# 如果出现 ⚠️，那大概率是某两个数字挨得太近被当成一个块了（粘连）
