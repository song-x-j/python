# -*- coding: utf-8 -*-
# Day 11 · 函数参数进阶：位置参数、默认参数、关键字参数
# 每行都有注释

# ============================================================
# 案例①：函数参数的三种用法
# ============================================================

# 这行是：定义一个打招呼函数，有两个参数
# 用法：def 函数名(参数1, 参数2):
# name 是位置参数，调用时必须传
# greeting 是默认参数，等于"你好"，调用时不传就用默认值
def say_hello(name, greeting="你好"):
    # 这行是：打印打招呼的话
    # 用法：f-string 把变量嵌进字符串
    print(f"{greeting}，{name}！")


# 这行是：位置参数调用——按顺序传，第一个对应name，第二个对应greeting
print("案例①-1 位置参数：")
say_hello("小明")           # 只传name，greeting用默认值"你好"
say_hello("小红", "早上好")  # 传两个，greeting变成"早上好"

# 这行是：关键字参数调用——写清楚参数名，顺序可以乱
print("\n案例①-2 关键字参数：")
say_hello(greeting="晚上好", name="小刚")  # 顺序反了，但写了参数名，Python认得

# 这行是：定义一个计算平均分的函数，支持默认及格线
# 用法：def 函数名(参数, 默认参数=值):
def calc_avg(scores, pass_line=60):
    avg = sum(scores) / len(scores)
    # 这行是：数一下及格人数
    # 用法：列表推导式筛及格，len() 数个数
    pass_count = len([s for s in scores if s >= pass_line])
    return avg, pass_count   # 返回多个值（元组）


# 这行是：调用函数，传成绩列表，及格线用默认60
print("\n案例①-3 计算平均分：")
s1 = [85, 90, 55, 76]
avg1, p1 = calc_avg(s1)               # 不传及格线，用默认60
print(f"成绩{s1} → 平均分{avg1:.1f}，及格人数{p1}")

# 这行是：调用函数，指定及格线为70
avg2, p2 = calc_avg(s1, pass_line=70)  # 关键字参数指定及格线
print(f"及格线改成70 → 平均分{avg2:.1f}，及格人数{p2}")

print("-" * 50)


# ============================================================
# 案例②：把成绩系统功能封装成函数
# ============================================================

# 这行是：学生数据存在列表里
students = []


# 这行是：函数1——添加学生
# 用法：def add_student(姓名, 成绩)：把添加逻辑打包
def add_student(name, score):
    students.append({"name": name, "score": score})
    print(f"已添加：{name} - {score}分")


# 这行是：函数2——查看所有学生
def show_all():
    if len(students) == 0:
        print("还没有学生记录。")
    else:
        print("所有学生：")
        for i, stu in enumerate(students, 1):
            print(f"  {i}. {stu['name']} - {stu['score']}分")


# 这行是：函数3——按名字查学生
# 用法：def 函数名(要查的名字)：
def find_student(keyword):
    found = [stu for stu in students if keyword in stu["name"]]
    if found:
        for stu in found:
            print(f"找到：{stu['name']} - {stu['score']}分")
    else:
        print("没找到。")


# 这行是：函数4——统计平均分
def show_stats():
    if len(students) == 0:
        print("没有学生数据。")
        return
    scores = [stu["score"] for stu in students]
    avg = sum(scores) / len(scores)
    print(f"共{len(scores)}人，平均分{avg:.1f}，最高{max(scores)}，最低{min(scores)}")


# 这行是：主程序——像菜单一样调用各个函数
print("案例②：函数版成绩系统")
add_student("小明", 85)
add_student("小红", 55)
add_student("小刚", 92)

print()
show_all()

print()
find_student("红")

print()
show_stats()
