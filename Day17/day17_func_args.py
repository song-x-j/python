# day17_func_args.py
# 主线案例1：函数参数进阶——位置参数、默认参数、关键字参数
# 教材对应：《利用Python进行数据分析》第3章（内建数据结构、函数和文件）函数部分
# 用法：直接运行，看每种参数怎么传、各自什么效果

# 1. 位置参数：按顺序传参，位置一一对应，最基础的用法
def greet(name, city):
    # name和city都是位置参数，调用时按顺序填写
    return f"{name}来自{city}"

print(greet("小明", "济南"))  # 按顺序传："小明"给name，"济南"给city

# 2. 默认参数：定义时给参数一个默认值，调用时不传就用默认值
def greet2(name, city="北京"):
    # city有默认值"北京"，这个参数调用时可以省略
    # 注意规则：默认参数必须写在普通参数后面，否则语法报错
    return f"{name}来自{city}"

print(greet2("小红"))          # 省略city，自动用默认值"北京"
print(greet2("小红", "上海"))  # 传了city，覆盖默认值

# 3. 关键字参数：调用时用 参数名=值 指定，这样不用管顺序
def order(name, qty, price):
    # 三个都是位置参数，但调用时可以全部用关键字来传
    return f"{name} x{qty} = {qty * price}元"

print(order("苹果", 3, 5))             # 全用位置传参
print(order(price=5, qty=3, name="苹果"))  # 全用关键字，顺序打乱也可以
print(order("苹果", qty=3, price=5))   # 混合：位置参数在前，关键字参数在后

# 4. 实战场景：爬虫请求函数常把可选参数设计成默认参数
def fetch(url, timeout=10, retry=0):
    # 默认参数让调用者可以少写：不传timeout就用10秒，不传retry就不重试
    # 这里只演示参数设计，不真的发请求
    msg = f"请求{url}，超时{timeout}秒，重试{retry}次"
    return msg

print(fetch("https://book.douban.com"))          # 全用默认
print(fetch("https://book.douban.com", retry=3)) # 只改retry，关键字指定
