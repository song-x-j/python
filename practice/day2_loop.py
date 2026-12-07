# -*- coding: utf-8 -*-
"""
Day 2 · 条件判断 + 循环
知识点：for 循环、while 循环、range()、嵌套循环、break/continue
运行方式：PyCharm 右键 -> Run
"""

# ============ 练习1：累加求和（for 循环 + range） ============
# 用 for 循环计算 1+2+3+...+100
total = 0
for i in range(1, 101):   # range(1,101) 生成 1~100（含头不含尾）
    total = total + i     # 累加
print(f"练习1：1+2+...+100 = {total}")
# ============ 练习2：while 循环版累加 ============
n = 1
total2 = 0
while n <= 100:
    total2 = total2 + n
    n = n + 1
print(f"练习2：while 版结果 = {total2}")

# ============ 练习3：九九乘法表（嵌套循环） ============
print("\n练习3：九九乘法表")
for i in range(1, 10):        # 外层循环：行
    for j in range(1, i + 1): # 内层循环：列（只到 i）
        print(f"{j}x{i}={i*j}", end="  ")
    print()                   # 换行

# ============ 练习4：质数判断（循环 + 条件 + break） ============
print("\n练习4：判断 97 是不是质数")
num = 97
is_prime = True
for k in range(2, num):       # 从2试到num-1
    if num % k == 0:          # 如果能被整除
        is_prime = False
        break                 # 不是质数，提前结束
if is_prime:
    print(f"{num} 是质数")
else:
    print(f"{naum} 不是质数")

# ============ 练习5：打印 100 以内所有偶数（continue） ============
print("\n练习5：100 以内的偶数（用 continue 跳过奇数）")
for m in range(1, 101):
    if m % 2 == 1:   # 奇数
        continue     # 跳过本次循环，不执行后面的 print
    print(m, end=" ")
print()

print("\nDay 2 全部完成！")
for i in range(1,10):
    for j in range(1,i+1):
        print(f"{i}*{j}={i*j}",end=' ' )
    print()
a=99
b=False
for i in range(2,a):
    if a%i==0:
        b=True
        break
    else:
        print("a不是质数")
for i in range(0,101,2):
    print(i,end=" ")
print()
