# -*- coding: utf-8 -*-
# Day 8 · json 模块 + 学生成绩管理系统
# 每行都有注释，看懂每一行再往下走

# ============================================================
# 案例①：json 是什么？怎么存？怎么读？
# ============================================================

# 这行是：导入 json 模块（Python 自带的，专门用来存 JSON 数据）
# 用法：import json 之后，就能用 json.dump() 存、json.load() 读
import json

# 这行是：做一个学生字典（Day3 学过字典，就是带标签的数据）
# 用法：{"键": 值}，一个学生就是一条记录
student = {
    "name": "小明",       # 键 name，值是姓名（字符串）
    "age": 18,            # 键 age，值是年龄（数字）
    "score": 95,          # 键 score，值是成绩（数字）
    "hobbies": ["打篮球", "写代码"]   # 键 hobbies，值是列表（多个爱好）
}

# 这行是：把字典存成 JSON 文件
# 用法：json.dump(要存的数据, open(文件名, "w", encoding="utf-8"))
# 区别于 Day5 的手动写文本：json.dump 会自动把字典翻译成 JSON 格式
with open("students.json", "w", encoding="utf-8") as f:
    # indent=2 是让文件里的内容缩进排版，人看着舒服
    # ensure_ascii=False 是让中文正常显示，不要变成 \uXXXX 这种乱码
    json.dump(student, f, indent=2, ensure_ascii=False)

# 这行是：从 JSON 文件读回来
# 用法：json.load(open(文件名, "r", encoding="utf-8"))
# 它会自动把 JSON 文件翻译回 Python 字典
with open("students.json", "r", encoding="utf-8") as f:
    loaded = json.load(f)   # loaded 就是读回来的字典

# 这行是：打印读回来的内容，确认一模一样
# 用法：print 一个字典，它会自动展开成 {键: 值} 的样子
print("案例①：存进去再读回来的学生信息：")
print(loaded)
print("姓名是：", loaded["name"], "成绩是：", loaded["score"])
print("-" * 50)


# ============================================================
# 案例②：学生成绩管理系统（综合运用 Day1~8 所有知识）
# ============================================================

# 这行是：定义文件名，数据都存在这个 JSON 文件里
# 用法：变量存文件名，以后改路径只改这一处
DATA_FILE = "score_system.json"


# 这行是：定义一个函数 load_data，启动时从文件读学生数据
# 用法：def 函数名()：把重复用的代码打包起来
def load_data():
    # 这行是：try 试一下打开文件，如果文件不存在就返回空列表
    # 用法：try/except（Day1 学过），文件可能还没创建过
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)   # 文件存在 → 读回学生列表
    except FileNotFoundError:
        return []                 # 文件不存在 → 返回空列表（第一次用）


# 这行是：定义一个函数 save_data，把学生列表存回文件
# 用法：每次增删改之后都调用它，数据就不会丢
def save_data(stu_list):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        # indent=2 排版好看，ensure_ascii=False 中文正常
        json.dump(stu_list, f, indent=2, ensure_ascii=False)


# 这行是：程序一启动就把历史数据读进来
# 用法：调用 load_data() 函数，返回的列表存到 students 变量
students = load_data()

# 这行是：打印欢迎语
print("=" * 40)
print("  学生成绩管理系统")
print("=" * 40)

# 这行是：主循环——程序的大框架，一直循环直到用户选 5 退出
# 用法：while True 是死循环，里面用 break 跳出
while True:
    # 这行是：打印菜单
    print("\n----- 菜单 -----")
    print("1. 添加学生")
    print("2. 查看所有学生")
    print("3. 查询某个学生")
    print("4. 算平均分")
    print("5. 退出")

    # 这行是：让用户输入选择
    # 用法：input() 拿到的是字符串，要转成 int 才能比较
    choice = input("请输入选项 1-5：")

    # ===== 选项 1：添加学生 =====
    if choice == "1":
        # 这行是：让用户输入姓名
        name = input("输入姓名：")
        # 这行是：让用户输入成绩，用 try/except 防止输入不是数字
        try:
            score = float(input("输入成绩："))
        except ValueError:
            print("成绩必须是数字！这次没添加成功。")
            continue   # continue = 跳过本次循环，回到菜单

        # 这行是：把新学生做成字典，追加到列表里
        students.append({"name": name, "score": score})
        save_data(students)   # 立刻存文件，防止关掉程序数据丢了
        print(f"已添加：{name}成绩 {score}")

    # ===== 选项 2：查看所有学生 =====
    elif choice == "2":
        if len(students) == 0:
            print("还没有任何学生记录。")
        else:
            print("\n所有学生：")
            # enumerate 是 Python 内置函数，一边遍历一边给出序号（从1开始）
            # 用法：enumerate(列表, 1) 每次循环拿到 (序号, 元素)
            for i, stu in enumerate(students, 1):
                print(f"  {i}. {stu['name']} - {stu['score']}分")

    # ===== 选项 3：查询某个学生 =====
    elif choice == "3":
        keyword = input("输入要查的姓名：")
        found = False   # 标记有没有找到，默认没找到
        for stu in students:
            # 这行是：判断用户输入的名字是否在学生姓名里（支持模糊查找）
            # 用法：if 关键词 in 字符串：包含关系
            if keyword in stu["name"]:
                print(f"  找到：{stu['name']} - {stu['score']}分")
                found = True
        if not found:
            print("没找到这个人。")

    # ===== 选项 4：算平均分 =====
    elif choice == "4":
        if len(students) == 0:
            print("还没学生，没法算平均分。")
        else:
            # 这行是：用列表推导式（Day6 学过）取出所有成绩
            # 用法：[stu["score"] for stu in students] 把每个学生的成绩收集成新列表
            scores = [stu["score"] for stu in students]
            avg = sum(scores) / len(scores)   # 总分 ÷ 人数 = 平均分
            print(f"共 {len(students)} 人，平均分 {avg:.2f}")
            print(f"最高 {max(scores)} 分，最低 {min(scores)} 分")

    # ===== 选项 5：退出 =====
    elif choice == "5":
        save_data(students)   # 退出前再存一次，保险
        print("再见！数据已保存。")
        break   # break = 跳出 while 循环，程序结束

    # ===== 输了别的 =====
    else:
        print("没有这个选项，请输入 1-5。")
