# -*- coding: utf-8 -*-
"""
Day 7 · 模块 import（random / math）
案例①：学会 import 导入内置模块，用 random 和 math
案例②：综合运用 —— 随机生成学生成绩，保存文件，读回统计（串起 Day3/5/6）
运行方式：PyCharm 右键 -> Run
"""

# ============================================================
# 案例①：import 是什么？
# 一句话：import = 把别人写好的工具包拿进来用
# Python 自带很多"工具箱"（模块），import 之后就能用里面的函数
# ============================================================

# 这行是：导入 random 模块（随机数工具箱）
# 用法：import 模块名；import random 后就能用 random.xxx 的函数
import random

# 这行是：导入 math 模块（数学工具箱）
# 用法：import math 后就能用 math.xxx 的函数
import math

print("========== 案例①：import 基础 ==========")

# 这行是：random.randint(1, 100) 生成 1~100 的随机整数（含两端）
# 用法：random.randint(最小值, 最大值)，每次运行结果不同
print("随机整数:", random.randint(1, 100))

# 这行是：random.choice(列表) 从列表里随机挑一个
# 用法：random.choice([...])，常用于抽签
names = ["小明", "小红", "小刚", "小丽"]
print("随机抽签:", random.choice(names))

# 这行是：random.uniform(60, 100) 生成 60~100 的随机小数
# 用法：random.uniform(最小值, 最大值)，分数带小数
print("随机小数成绩:", round(random.uniform(60, 100), 1))

# 这行是：math.sqrt(81) 开平方
# 用法：math.sqrt(数字)，返回平方根
print("81 的平方根:", math.sqrt(81))

# 这行是：math.floor(3.7) 向下取整；math.ceil(3.2) 向上取整
# 用法：floor = 向下(取小的整数)，ceil = 向上(取大的整数)
print("floor(3.7) =", math.floor(3.7), " ceil(3.2) =", math.ceil(3.2))

# 这行是：math.pi 是圆周率常量
# 用法：直接拿过来用，不用自己背 3.14159
print("圆周率:", math.pi)


# ============================================================
# 案例②：综合实战 —— 随机成绩系统（串起前几天的知识）
# ============================================================

print("\n========== 案例②：随机成绩系统 ==========")

# 这行是：定义学生名单（列表，Day3 学过）
# 用法：列表存多个名字，后面循环给每个人随机分数
student_names = ["小明", "小红", "小刚", "小丽", "小宇"]

# 这行是：定义空列表，存所有学生字典
# 用法：最终结构是 [{"name":..., "score":...}, ...]，和 Day6 一致
students = []

# 这行是：for 循环遍历每个名字
# 用法：for 变量 in 列表，逐个处理
for name in student_names:
    # 这行是：random.randint 生成 60~100 的随机成绩
    # 用法：给每个人一个随机分数
    score = random.randint(60, 100)
    # 这行是：把名字和分数组装成字典，追加到列表
    # 用法：列表.append(字典)，Day3/Day6 的结构
    students.append({"name": name, "score": score})

# 这行是：打印生成的成绩单
# 用法：for 遍历字典列表
print("生成的学生成绩:")
for stu in students:
    # 这行是：f-string 格式化打印（Day3 学过）
    # 用法：f"{字典['键']}" 取出值
    print(f"  {stu['name']}: {stu['score']}分")

# 这行是：把成绩保存到文件（Day5 学的文件写入）
# 用法：open(文件名, "w", encoding="utf-8")，with 自动关闭
with open("day7_scores.txt", "w", encoding="utf-8") as f:
    # 这行是：for 循环把每个学生写成一行"名字,分数"
    # 用法：f.write("字符串\n")，\n 是换行
    for stu in students:
        f.write(f"{stu['name']},{stu['score']}\n")
print("\n成绩已保存到 day7_scores.txt")

# 这行是：从文件读回来（Day5 的读取 + Day6 的清洗）
# 用法：try/except 防止文件不存在崩溃
saved_students = []
try:
    # 这行是：只读模式打开文件
    # 用法："r" 读模式，encoding="utf-8" 防乱码
    with open("day7_scores.txt", "r", encoding="utf-8") as f:
        # 这行是：readlines() 读所有行
        # 用法：返回字符串列表，每行末尾带换行符
        lines = f.readlines()
        # 这行是：for 遍历每一行
        # 用法：逐个处理
        for line in lines:
            # 这行是：strip() 去掉换行和空格（Day6 学过）
            # 用法：字符串.strip()
            line = line.strip()
            # 这行是：跳过空行
            # 用法：if not line 判断空字符串
            if not line:
                continue
            # 这行是：split(",") 按逗号拆分
            # 用法：返回 ["名字", "分数"]
            parts = line.split(",")
            # 这行是：转成字典加进列表
            # 用法：int(parts[1]) 分数转整数
            saved_students.append({"name": parts[0], "score": int(parts[1])})
except FileNotFoundError:
    # 这行是：文件不存在时的提示
    # 用法：except 捕获异常，程序不崩溃
    print("文件不存在！")

# 这行是：列表推导式提取所有分数（Day6 学过）
# 用法：[stu["score"] for stu in 列表]
all_scores = [stu["score"] for stu in saved_students]

# 这行是：计算平均分
# 用法：sum(列表) / len(列表)
avg = sum(all_scores) / len(all_scores)

# 这行是：max/min 找最高最低分（Python 内置函数）
# 用法：max(列表) 最大值，min(列表) 最小值
print(f"\n统计结果：共 {len(all_scores)} 人，平均 {avg:.1f} 分，最高 {max(all_scores)}，最低 {min(all_scores)}")

# 这行是：收尾提示
# 用法：print
print("\nDay 7 完成！记得用 git add + git commit 存档今天代码。")
