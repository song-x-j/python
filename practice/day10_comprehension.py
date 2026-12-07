# -*- coding: utf-8 -*-
# Day 10 · 推导式进阶：列表推导式加条件 + 字典推导式
# 每行都有注释

# ============================================================
# 案例①：推导式的三种用法
# ============================================================

# 这行是：先准备一组学生成绩（列表）
# 用法：一个普通列表，后面用推导式处理它
scores = [55, 88, 92, 40, 76, 61, 33, 95]

# 这行是：列表推导式——把每个成绩变成"百分制转十分制"
# 用法：[表达式 for 变量 in 列表]
# 意思：从 scores 里逐个取出 score，每个都除以10，组成新列表
tenths = [score / 10 for score in scores]
print("案例①-1 成绩转十分制：", tenths)

# 这行是：列表推导式加 if 条件——只保留及格的（>=60）
# 用法：[表达式 for 变量 in 列表 if 条件]
# 意思：从 scores 里逐个取出 score，只有 >=60 的才放进新列表
passed = [score for score in scores if score >= 60]
print("案例①-2 及格的成绩：", passed)

# 这行是：列表推导式加 if-else——及格的标记为及格，不及格标记为补考
# 用法：[A if 条件 else B for 变量 in 列表]
# 注意：if-else 写在前面，和纯 if 过滤位置不一样！
labels = ["及格" if score >= 60 else "补考" for score in scores]
print("案例①-3 每个成绩的判定：", labels)

# 这行是：字典推导式——快速生成一个字典
# 用法：{键表达式: 值表达式 for 变量 in 列表}
# 意思：把数字1到5，生成 {1:1, 2:4, 3:9, 4:16, 5:25}（平方表）
square_dict = {n: n * n for n in range(1, 6)}
print("案例①-4 平方字典：", square_dict)

print("-" * 50)


# ============================================================
# 案例②：从学生数据里筛选及格/不及格，统计人数
# ============================================================
import json

# 这行是：准备一组学生数据（列表里每个元素是字典）
# 用法：和你成绩管理系统里的数据结构一样
students = [
    {"name": "小明", "score": 85},
    {"name": "小红", "score": 55},
    {"name": "小刚", "score": 92},
    {"name": "小丽", "score": 48},
    {"name": "小强", "score": 76},
]

# 这行是：用列表推导式筛出及格的学生（score >= 60）
# 用法：[元素 for 元素 in 列表 if 条件]
# 这里 stu 是每个学生字典，stu["score"] 取成绩
passed_students = [stu for stu in students if stu["score"] >= 60]
failed_students = [stu for stu in students if stu["score"] < 60]

# 这行是：打印结果
print("案例②-1 及格的学生：")
for stu in passed_students:
    print(f"  {stu['name']} - {stu['score']}分")

print("案例②-2 不及格的学生：")
for stu in failed_students:
    print(f"  {stu['name']} - {stu['score']}分")

# 这行是：统计人数——len() 数列表长度
# 用法：len(列表) 返回列表里有几个元素
print(f"\n及格人数：{len(passed_students)} 人")
print(f"不及格人数：{len(failed_students)} 人")

# 这行是：用推导式只提取及格学生的名字（只要名字不要成绩）
# 用法：[stu["name"] for stu in ...] 只取名字
passed_names = [stu["name"] for stu in passed_students]
print("及格学生名单：", passed_names)

# 这行是：字典推导式——生成 {姓名: 成绩} 的字典，方便按名字查
# 用法：{stu["name"]: stu["score"] for stu in 列表}
score_dict = {stu["name"]: stu["score"] for stu in students}
print("成绩字典（按名字查分）：", score_dict)
print("小红的成绩是：", score_dict["小红"])
