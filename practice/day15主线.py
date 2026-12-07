# ========== Day15 主线：try-except 异常处理 ==========
# 核心作用：捕获程序运行中的错误，不让程序直接崩溃，保证后续代码继续运行
# 爬虫必用：网络超时、页面404、标签找不到、数据格式错误，都可以靠异常处理兜底

# ========== 示例1：基础异常捕获（最通用写法） ==========
print("===== 示例1：基础try-except =====")

# try 关键字：包裹可能会出错的代码块
try:
    # 尝试把字符串"abc"转换成整数
    # int()只能转数字格式的字符串，转字母会触发ValueError
    num = int("999")
    # 如果上一行报错，这行永远不会执行
    print("转换成功，数字是：", num)

# except 关键字：捕获错误，出错后执行这里的代码
# Exception as e：捕获所有类型的错误，并把错误信息存到变量e里
except Exception as e:
    # 打印具体的错误信息
    print("捕获到错误：", e)

# 这行在try-except结构外面，不管有没有出错都会执行
# 证明程序没有崩溃，还能继续往下运行
print("程序继续运行\n")


# ========== 示例2：按错误类型分别捕获 ==========
print("===== 示例2：分类型捕获错误 =====")

try:
    # 从键盘输入内容，转成整数
    a = int(input("请输入被除数："))
    b = int(input("请输入除数："))
    # 计算除法结果
    res = a / b
    print("计算结果：", res)

# 捕获 ValueError：输入的不是数字时触发
except ValueError:
    print("错误：你输入的不是有效数字！")

# 捕获 ZeroDivisionError：除数为0时触发
except ZeroDivisionError:
    print("错误：除数不能为0！")

print("\n")


# ========== 示例3：爬虫场景标准写法（实战必用） ==========
# 导入requests模块，用来发送网络请求
import requests

print("===== 示例3：爬虫网络请求异常捕获 =====")

# 定义目标爬取地址
url = "https://movie.douban.com/top250"
# 定义请求头，伪装成浏览器，避免被反爬拦截
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

try:
    # 发送GET请求，带上请求头，设置超时时间5秒
    # timeout=5：最多等待5秒，没响应就报错，防止程序永久卡死
    resp = requests.get(url, headers=headers, timeout=5)
    # 主动检查响应状态，403/404/500等错误会主动抛出异常
    resp.raise_for_status()
    # 设置网页编码，防止中文乱码
    resp.encoding = "utf-8"
    # 打印成功信息
    print("请求成功，状态码：", resp.status_code)

# 捕获所有异常，打印失败原因
except Exception as err:
    print("请求失败：", err)


# ========== 补充：finally 子句 ==========
# 无论有没有出错，finally里的代码一定会执行
# 通常用来关闭文件、释放资源
print("\n===== 补充：finally用法 =====")
try:
    f = open("test.txt", "w", encoding="utf-8")
    f.write("测试内容")
except Exception as e:
    print("文件操作出错：", e)
finally:
    # 不管写文件成功还是失败，都关闭文件释放资源
    f.close()
    print("文件已关闭")