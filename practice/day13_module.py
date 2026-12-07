# -*- coding: utf-8 -*-
# Day 13 主线：使用自己写的模块
# 每行都有注释

# 这行是：导入我们自己写的模块
# 用法：import 文件名（不要加.py后缀）
# 就像 import json 一样，my_utils.py 就是一个模块
import my_utils

# 这行是：也可以只导入需要的函数
# 用法：from 模块名 import 函数名
from my_utils import calc_avg, print_line

# ============================================================
# 案例①：用自己写的模块处理成绩
# ============================================================
print("=== 案例①：用自己写的模块 ===")

scores = [85, 92, 55, 76, 40, 99]

# 这行是：调用模块里的函数
# 用法：模块名.函数名()
avg = my_utils.calc_avg(scores)
print(f"全班成绩：{scores}")
print(f"平均分：{avg:.1f}")

# 这行是：判断每个人是否及格
print_line("=", 30)
for s in scores:
    status = "及格" if my_utils.is_pass(s) else "不及格"
    comment = my_utils.grade_comment(s)
    print(f"成绩{s} → {status} → 评语：{comment}")

print("-" * 50)


# ============================================================
# 案例②：模块的好处——成绩系统复用
# ============================================================
print("=== 案例②：模块复用 ===")

# 这行是：假设有两个班的成绩
class_a = [78, 85, 90, 66]
class_b = [55, 60, 72, 48]

# 这行是：直接用模块里的函数算两个班的平均分
avg_a = calc_avg(class_a)   # 因为上面 from import 了，可以直接用函数名
avg_b = calc_avg(class_b)

print(f"A班平均分：{avg_a:.1f}")
print(f"B班平均分：{avg_b:.1f}")

# 这行是：用 print_line 打印分隔线
print_line("*", 30)

# 这行是：比较哪个班更好
if avg_a > avg_b:
    print("A班成绩更好！")
else:
    print("B班成绩更好！")
