# -*- coding: utf-8 -*-
# Day 9 · 异常处理进阶：try/except/else/finally + raise
# 每行都有注释

# ============================================================
# 案例①：try/except/else/finally 完整结构
# ============================================================
# 这行是：先写一个函数，专门用来安全地读一个数字
# 用法：def 函数名()：把重复用的代码打包
def ask_number():
    # 这行是：try 块 = 试试执行里面的代码
    # 用法：可能出错的代码都放 try 里面
    try:
        # 这行是：让用户输入，转成整数
        # 用法：input() 拿到的是字符串，int() 转成整数
        # 如果用户输入的不是数字（比如输了 abc），这里会报 ValueError
        num = int(input("请输入一个整数："))
    # 这行是：except 块 = 如果 try 里出错了，就执行这里
    # 用法：except 错误类型：专门接这种错误
    except ValueError:
        # 这行是：输入不是数字时，提示用户
        print("你输的不是整数！这次不算。")
        # 这行是：return 直接结束函数，不往下走了
        return None
    # 这行是：else 块 = 如果 try 里没出错，就执行这里
    # 用法：没有异常才执行的代码放 else
    else:
        print(f"你输入的数字是 {num}，看起来没问题。")
    # 这行是：finally 块 = 不管出不出错，最后都执行这里
    # 用法：通常用来收尾（比如关文件、关数据库）
    finally:
        print("（这行不管成功失败都会打印）")

    # 这行是：把读到的数字返回出去
    return num


# 这行是：调用函数测试
print("=== 案例①：异常处理四件套 ===")
result = ask_number()
print("函数返回值是：", result)
print("-" * 50)


# ============================================================
# 案例②：升级成绩系统——成绩必须在 0~100 之间
# ============================================================
# 这行是：定义一个函数，专门用来获取合法成绩
# 用法：def 函数名(提示语)：函数可以接收参数
def get_score(prompt):
    # 这行是：while True 死循环，直到用户输入合法才跳出
    # 用法：不断问用户，直到拿到正确答案
    while True:
        try:
            # 这行是：让用户输入，转成浮点数
            score = float(input(prompt))
            # 这行是：用 if 判断成绩范围
            # 用法：如果成绩不在 0~100 之间，就主动报错
            if score < 0 or score > 100:
                # 这行是：raise 主动抛出异常
                # 用法：raise 错误类型("错误说明")
                # 你可以理解为：自己制造一个错误，让下面的 except 接住
                raise ValueError("成绩必须在0到100之间！")
            # 这行是：如果走到这里，说明成绩合法，返回它
            return score
        except ValueError as e:
            # 这行是：except 接住错误，打印错误信息
            # 用法：as e 把错误对象存到变量 e 里，print(e) 显示具体原因
            print("输入不合法：", e)
            print("请重新输入。")


# 这行是：主程序
print("=== 案例②：成绩录入（自动校验0~100）===")
# 这行是：调用 get_score 函数，它会反复问，直到你输对
math = get_score("请输入数学成绩（0-100）：")
chinese = get_score("请输入语文成绩（0-100）：")
# 这行是：算总分和平均分
total = math + chinese
avg = total / 2
# 这行是：f-string 格式化输出，.2f 保留两位小数
print(f"数学 {math} 分，语文 {chinese} 分")
print(f"总分 {total}，平均分 {avg:.2f}")
