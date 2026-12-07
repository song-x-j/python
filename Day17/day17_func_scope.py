# day17_func_scope.py
# 主线案例2：变量作用域——全局变量和局部变量的边界
# 教材对应：《利用Python进行数据分析》第3章函数部分
# 用法：直接运行，观察每个print的输出，理解作用域规则

# 全局变量：在函数外面定义，整个文件任何位置都能读取
site = "豆瓣读书"

def show_site():
    # 函数内部可以直接读取全局变量，不需要任何声明
    print("函数里读取全局变量：", site)

show_site()  # 输出：豆瓣读书

# 局部变量：在函数内部定义，只在这个函数里有效，外面访问不到
def make_num():
    x = 10  # x是局部变量，函数结束就销毁
    return x

print("函数返回值：", make_num())
# print(x)  # 如果取消这行注释会报错：NameError，因为x出不了函数

# 修改全局变量：必须在函数里用 global 声明，否则改的是局部副本
count = 0  # 全局变量

def add_one():
    global count  # global声明：告诉Python"我要修改的是全局的那个count"
    count += 1    # 这行才真的改到全局变量

add_one()
add_one()
print("用global修改后的全局count：", count)  # 输出2

# 不声明global会怎样：函数里会新建一个同名局部变量，全局不受影响
num = 100  # 全局变量

def try_change():
    num = 5  # 没有global声明，这里的num是函数内的局部变量
    print("函数内的num：", num)  # 输出5

try_change()          # 输出5
print("函数外的num：", num)     # 输出100，全局变量没被改动

# 小结：
# - 读取全局变量：直接读，不用声明
# - 修改全局变量：必须 global 声明
# - 函数参数、函数内赋值的变量：都是局部变量
