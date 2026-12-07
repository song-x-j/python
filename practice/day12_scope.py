# -*- coding: utf-8 -*-
# Day 12 · 作用域（局部/全局变量）+ 学生系统加删除功能
# 每行都有注释

# ============================================================
# 案例①：局部变量 vs 全局变量
# ============================================================

# 这行是：定义一个全局变量——在函数外面定义的，整个程序都能看到
# 用法：在所有 def 外面写的变量就是全局变量
app_name = "学生管理系统"


# 这行是：定义一个函数
def show_app_name():
    # 这行是：函数里面可以读全局变量
    # 用法：函数内直接用外面定义的变量名
    print("函数内读到的应用名：", app_name)

    # 这行是：在函数内部定义一个变量——这是局部变量
    # 用法：函数里定义的变量，只有这个函数内部能用
    local_var = "我是函数内部的局部变量"
    print("函数内的局部变量：", local_var)


# 这行是：调用函数
print("=== 案例①：作用域 ===")
show_app_name()

# 这行是：函数外面也能读全局变量
print("函数外也能读到：", app_name)

# 这行是：下面这行如果取消注释会报错！
# 因为 local_var 是函数内部的变量，函数外面看不到它
# print(local_var)   # ❌ NameError: name 'local_var' is not defined

# 这行是：global 关键字——在函数内部修改全局变量
# 用法：函数里要改全局变量，必须先写 global 声明
score_count = 0   # 全局变量，统计添加了多少个学生


def add_count():
    global score_count   # 告诉 Python：我要在函数里改这个全局变量
    score_count = score_count + 1   # 修改全局变量


# 这行是：测试
add_count()
add_count()
print(f"添加了 {score_count} 个学生（全局变量被函数改了）")

print("-" * 50)


# ============================================================
# 案例②：给学生系统加删除功能（综合运用）
# ============================================================
import json

# 这行是：数据文件
DATA_FILE = "day12_students.json"
students = []


# 这行是：加载数据
def load_data():
    global students   # 声明要修改全局变量 students
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            students = json.load(f)
    except FileNotFoundError:
        students = []


# 这行是：保存数据
def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(students, f, indent=2, ensure_ascii=False)


# 这行是：添加学生
def add_student(name, score):
    students.append({"name": name, "score": score})
    save_data()
    print(f"已添加：{name} - {score}分")


# 这行是：删除学生——按姓名删除
# 用法：遍历列表，找到要删的，用 pop 删掉
def delete_student(name):
    global students   # 要修改全局列表，声明 global
    found_index = -1   # 记录要删的位置，默认-1=没找到
    for i, stu in enumerate(students):
        if stu["name"] == name:
            found_index = i
            break   # 找到第一个就停

    if found_index == -1:
        print(f"没找到叫{name}的学生")
    else:
        removed = students.pop(found_index)   # pop(位置) 删除并取出那个元素
        save_data()
        print(f"已删除：{removed['name']} - {removed['score']}分")


# 这行是：查看所有
def show_all():
    if len(students) == 0:
        print("（暂无学生）")
    else:
        for i, stu in enumerate(students, 1):
            print(f"  {i}. {stu['name']} - {stu['score']}分")


# 这行是：主程序演示
print("=== 案例②：学生系统（带删除功能）===")
load_data()   # 先加载历史数据

# 添加几个学生
add_student("小明", 85)
add_student("小红", 55)
add_student("小刚", 92)

print("\n删除前：")
show_all()

# 删除小红
print("\n--- 删除小红 ---")
delete_student("小红")

print("\n删除后：")
show_all()

# 试删不存在的人
print("\n--- 尝试删除不存在的人 ---")
delete_student("不存在")
