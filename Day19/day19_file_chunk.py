# day19_file_chunk.py
# 主线案例1：文件操作进阶——大文件分块读取
# 教材对应：《利用Python进行数据分析》数据加载与存储
# 用法：直接运行（不需要联网）

import os  # os：操作系统相关功能，这里用来查文件大小

# ---------- 1. 先造一个"大文件"用于演示 ----------
# 为什么要学分块读取：文件太大时，一次 read() 全读进内存会内存爆炸（几GB的文件直接卡死）
# 正确做法：一次只读一小块（如1MB），边读边处理
big_file = "demo_big.txt"  # 演示用的大文件名
with open(big_file, "w", encoding="utf-8") as f:  # "w"写模式，utf-8编码
    for i in range(100000):                       # 循环10万次
        f.write(f"第{i}行：这是用来演示分块读取的数据内容\n")  # 每行写一段文字

size = os.path.getsize(big_file)                  # 获取文件字节大小
print(f"生成的演示文件大小：{size/1024/1024:.1f} MB")  # 转成MB显示

# ---------- 2. 错误示范：一次性全读（小文件没事，大文件会崩） ----------
with open(big_file, "r", encoding="utf-8") as f:
    all_text = f.read()          # read()不带参数=一次性读完整个文件
print(f"全量读取成功（小文件没问题）：{len(all_text)} 个字符")

# ---------- 3. 正确做法1：按指定大小分块读 ----------
# read(size)：每次只读size个字符，循环读到文件末尾
count = 0                # 统计读取的总字符数
with open(big_file, "r", encoding="utf-8") as f:
    while True:          # 无限循环
        chunk = f.read(4096)   # 每次只读4096个字符（约4KB）
        if not chunk:         # 读到空字符串=文件读完了
            break              # 跳出循环
        count += len(chunk)    # 累加本次块的长度
print(f"分块读取统计：共读 {count} 个字符")

# ---------- 4. 正确做法2：逐行读（文本文件最常用） ----------
# for line in f：文件对象本身可迭代，每次自动读一行，内存只占一行
line_num = 0             # 统计行数
with open(big_file, "r", encoding="utf-8") as f:
    for line in f:       # 一行一行拿
        line_num += 1    # 行数+1
        if line_num <= 3:   # 只看前3行验证内容
            print("  前几行示例：", line.strip())  # strip去掉行尾换行
print(f"逐行读取：共 {line_num} 行")

# ---------- 5. 实战场景：分块统计词频 ----------
# 场景：日志文件很大，要统计关键词出现次数——边读边数，不占内存
keyword = "演示"        # 要统计的关键词
count_kw = 0            # 关键词出现次数
with open(big_file, "r", encoding="utf-8") as f:
    for line in f:      # 逐行处理
        if keyword in line:   # 这一行包含关键词
            count_kw += 1     # 次数+1
print(f"关键词「{keyword}」出现次数：{count_kw}")

# 清理演示文件（演示完删掉，不占磁盘）
os.remove(big_file)     # 删除临时文件
print("演示文件已清理")
