# day17_func_lambda.py
# 主线案例3：lambda匿名函数——一句话定义的小函数
# 教材对应：《利用Python进行数据分析》第3章函数部分
# 用法：直接运行

# 普通函数写法：def + return，适合逻辑复杂的场景
def add(a, b):
    return a + b
print("普通函数：", add(1, 2))

# lambda写法：lambda 参数: 返回值，一行搞定，适合简单逻辑
# lambda没有函数名，所以叫"匿名函数"
add2 = lambda a, b: a + b
print("lambda函数：", add2(1, 2))

# lambda最常用的场景：作为 sorted 的排序依据（key参数）
# sorted(列表, key=排序函数)：key函数决定"按什么排序"
books = [("活着", 9.3), ("三体", 9.0), ("百年孤独", 9.2)]
# lambda x: x[1] 表示取每个元组的第2个元素（评分）作为排序依据
sorted_books = sorted(books, key=lambda x: x[1], reverse=True)
# reverse=True：从高到低
print("按评分从高到低：", sorted_books)

# lambda配合 max/min：找最大最小
prices = [10, 45, 3, 22, 8]
print("最高价：", max(prices, key=lambda x: x))

# lambda配合 filter：按条件筛选，留下True的元素
# filter返回迭代器，用list()转成列表才能看到结果
big = list(filter(lambda x: x > 10, prices))
print("大于10的价格：", big)

# lambda配合 map：对每个元素批量做同一个操作
# map(处理函数, 列表)：把每个元素都喂给函数处理
double = list(map(lambda x: x * 2, prices))
print("价格翻倍：", double)

# 爬虫里的lambda应用：评分字符串转float后再排序
raw_ratings = ["9.3", "9.0", "9.2", "8.7"]
# float(x)把字符串转数字，sort按数字大小排，否则"9.3"和"9.0"会按字典序排错
raw_ratings.sort(key=lambda x: float(x), reverse=True)
print("评分从高到低：", raw_ratings)
