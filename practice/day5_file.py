# -*- coding: utf-8 -*-
"""
Day 5 · 文件读写 + 异常处理
知识点：open() 打开文件、写入/读取、with 语句、try/except 处理文件错误
运行方式：PyCharm 右键 -> Run（会自动创建/读取文件）
"""

# ============================================================
# 第一部分：写入文件 —— 把数据保存到硬盘
# ============================================================

# 这行是：定义要保存的文件名（相对路径，存在当前目录下）
# 用法：文件名用字符串；.txt 是文本文件
filename = "students.txt"

# 这行是：打开文件准备写入，然后写入数据
# 用法：open(文件名, "w") —— "w" 表示 write（写模式）；with 会在用完自动关闭文件
with open(filename, "w", encoding="utf-8") as f:
    # 这行是：向文件写入一行文字（\n 是换行符）
    # 用法：f.write("内容")；每次 write 不会自动换行，要手动加 \n
    f.write("小明,90\n")
    # 这行是：再写一行
    f.write("小红,85\n")
    # 这行是：写第三行
    f.write("小刚,78\n")

# 这行是：提示写入完成
# 用法：print 反馈给用户
print(f"已写入 {filename}")

# 这行是：验证文件真的写进去了，读取文件内容
# 用法：open(文件名, "r") —— "r" 表示 read（读模式）
with open(filename, "r", encoding="utf-8") as f:
    # 这行是：read() 一次性读全部内容
    # 用法：返回字符串，包含文件所有文字
    content = f.read()

# 这行是：打印读到的内容（验证写入成功）
# 用法：print 显示
print("文件内容：")
print(content)


# ============================================================
# 第二部分：逐行读取 + 解析 —— 把"文本行"变成"数据"
# ============================================================

# 这行是：再次以读模式打开文件
# 用法：with 保证用后自动关闭
with open(filename, "r", encoding="utf-8") as f:
    # 这行是：readlines() 按行读取，返回一个列表，每行是一个元素
    # 用法：lines = ["小明,90\n", "小红,85\n", "小刚,78\n"]
    lines = f.readlines()

# 这行是：定义空列表，用来存解析后的学生（每个是字典）
# 用法：跟 Day3 一样的列表套字典结构
students = []
# 这行是：遍历每一行文字
# 用法：for 变量 in 列表
for line in lines:
    # 这行是：去掉行尾的换行符（\n），并去掉首尾空格
    # 用法：字符串.strip() 清除两端空白字符
    line = line.strip()
    # 这行是：跳过空行（防止文件末尾有空行导致报错）
    # 用法：if not 空字符串 —— 空字符串是 False
    if not line:
        # 这行是：continue 跳过这次循环
        # 用法：本次不处理，去下一行
        continue
    # 这行是：按逗号拆分成两部分
    # 用法：字符串.split(",") 返回列表，比如 "小明,90" -> ["小明", "90"]
    parts = line.split(",")
    # 这行是：取出名字（第一部分）
    # 用法：列表[0] 取第一个
    name = parts[0]
    # 这行是：取出成绩，并转成整数
    # 用法：int() 把字符串 "90" 变成数字 90；⚠️ 文件里读到的都是字符串！
    score = int(parts[1])
    # 这行是：组装成字典，加进列表
    # 用法：append 追加
    students.append({"name": name, "score": score})
# 这行是：打印解析后的学生列表
# 用法：print 显示，验证类型转换成功
print("解析后的学生：", students)

# 这行是：计算平均分（复用 Day3 的套路）
# 用法：累加
total = 0
# 这行是：遍历
# 用法：for 循环
for stu in students:
    # 这行是：累加成绩
    # 用法：字典取值
    total += stu["score"]
# 这行是：计算平均分
# 用法：总分 / 人数
avg = total / len(students)
# 这行是：打印平均分
# 用法：保留两位小数
print(f"平均分：{avg:.2f}")


# ============================================================
# 第三部分：异常处理 —— 文件不存在时不崩溃
# ============================================================

# 这行是：定义一个不存在的文件名（测试用）
# 用法：故意写一个不存在文件的名字
missing = "not_exist.txt"

# 这行是：try 尝试执行可能出错的代码
# 用法：try: 下面缩进的代码如果出错，不会崩溃，而是跳到 except
try:
    # 这行是：尝试打开不存在的文件（读模式）
    # 用法：文件不存在时 open() 会报 FileNotFoundError
    with open(missing, "r", encoding="utf-8") as f:
        # 这行是：读取内容（如果文件存在才会执行）
        data = f.read()
        # 这行是：打印内容
        print(data)
# 这行是：捕获"文件找不到"这种错误
# 用法：except 错误类型: —— 只处理这种错误，其他错误照常报错
except FileNotFoundError:
    # 这行是：打印友好提示（而不是让程序崩溃）
    # 用法：用户看到这个提示就知道原因了
    print(f"文件 {missing} 不存在，请检查文件名！")


# ============================================================
# 第四部分：完整版 —— 带异常处理的保存功能
# ============================================================

# 这行是：定义一个函数，把学生列表保存到文件
# 用法：参数1 是学生列表，参数2 是文件名
def save_students(student_list, file_name):
    # 这行是：打开文件写入（"w" 会覆盖旧内容）
    # 用法：with 自动关闭
    with open(file_name, "w", encoding="utf-8") as f:
        # 这行是：遍历每个学生
        # 用法：for 循环
        for stu in student_list:
            # 这行是：格式化成一行文字并写入
            # 用法：f-string；把名字和成绩用逗号连起来，加换行
            f.write(f"{stu['name']},{stu['score']}\n")
    # 这行是：打印保存成功
    # 用法：提示用户
    print(f"已保存 {len(student_list)} 个学生到 {file_name}")

# 这行是：定义一个函数，从文件加载学生（带异常处理）
# 用法：返回学生列表；文件不存在时返回空列表
def load_students(file_name):
    # 这行是：定义空列表
    # 用法：准备接收结果
    result = []
    # 这行是：尝试读取
    # 用法：try 保护
    try:
        # 这行是：打开文件读取
        # 用法：读模式
        with open(file_name, "r", encoding="utf-8") as f:
            # 这行是：按行读取
            # 用法：readlines()
            lines = f.readlines()
        # 这行是：逐行解析（和上面一样的套路）
        # 用法：for 循环
        for line in lines:
            # 这行是：去空白
            # 用法：strip()
            line = line.strip()
            # 这行是：跳过空行
            # 用法：if not
            if not line:
                # 这行是：继续下一行
                # 用法：continue
                continue
            # 这行是：拆分
            # 用法：split(",")
            parts = line.split(",")
            # 这行是：组装字典并加入列表
            # 用法：append；int() 转数字
            result.append({"name": parts[0], "score": int(parts[1])})
    # 这行是：文件不存在时
    # 用法：捕获 FileNotFoundError
    except FileNotFoundError:
        # 这行是：打印提示
        # 用法：友好反馈
        print(f"文件 {file_name} 不存在，返回空列表")
    # 这行是：返回结果
    # 用法：return 交回数据
    return result

# 这行是：演示保存 + 加载（先保存，再读回）
# 用法：函数复用
save_students(students, "saved_data.txt")
# 这行是：调用加载函数，拿到读回的学生
# 用法：函数返回列表
loaded = load_students("saved_data.txt")
# 这行是：打印加载结果
# 用法：验证保存→读取闭环
print("读回的学生：", loaded)
# 这行是：测试加载不存在的文件（异常处理生效）
# 用法：文件名不存在
empty = load_students("no_such_file.txt")
# 这行是：打印空列表结果（验证没崩溃）
# 用法：print
print("不存在的文件返回：", empty)

# 这行是：收尾提示
# 用法：print
print("\nDay 5 完成！明天学 Git：给代码做备份和版本管理。")
