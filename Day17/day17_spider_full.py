# day17_spider_full.py
# 爬虫案例3（翻页完整版）：爬全豆瓣图书Top250（10页）+ lambda实战
# 教材对应：《Python3网络爬虫开发实战》第2-3章 + 主线lambda知识应用
# 用法：直接运行，完成后生成 douban_top250.csv
# 注意：豆瓣有反爬，如果被拦截（输出"请求失败"），稍等片刻或换网络重试

import day17_spider_lib as lib  # 复用工具库里的3个封装函数

all_books = []  # 空列表：收集所有页的数据

# 豆瓣Top250翻页规律：start参数每25个一页，0、25、50……225共10页
for start in range(0, 250, 25):
    url = f"https://book.douban.com/top250?start={start}"
    soup = lib.get_page(url)  # 复用封装1：拿页面（失败会返回None）
    if soup is None:          # 请求失败：跳过这一页，程序不中断
        continue
    # 复用封装2：解析出这一页的书，extend合并进总列表
    all_books.extend(lib.parse_book_list(soup))
    print(f"第{start // 25 + 1}页完成，累计 {len(all_books)} 本")

# lambda实战1：按评分排序（评分是字符串，先转float再比大小）
# key=lambda b: float(b["评分"])：告诉sort按"评分转数字"排序
all_books.sort(key=lambda b: float(b["评分"]), reverse=True)  # 从高到低

# lambda实战2：用filter筛出9.5分以上的神作
top_books = list(filter(lambda b: float(b["评分"]) >= 9.5, all_books))
print(f"9.5分以上的神作：{len(top_books)} 本")

# lambda实战3：用map把每本书的评分从字符串转成数字（展示批量转换）
scores = list(map(lambda b: float(b["评分"]), all_books))
print(f"全部书平均分：{round(sum(scores) / len(scores), 2)}")

# 复用封装3：保存干净数据
lib.save_to_csv(all_books, "douban_top250.csv")
