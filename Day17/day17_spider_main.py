# day17_spider_main.py
# 爬虫案例3：用3个封装函数重写豆瓣图书爬虫——主程序仅3行核心调用
# 教材对应：《Python3网络爬虫开发实战》第2-3章 函数封装思想
# 用法：先确认 day17_spider_lib.py 与本文件在同一目录，然后直接运行本文件
# 验收标准：主程序核心调用只有3行（每行调用一个封装函数）

# 导入自己写的工具库（import后面不写.py后缀）
import day17_spider_lib as lib

# ---- 主程序：仅3行核心调用 ----
soup = lib.get_page("https://book.douban.com/top250?start=0")  # 第1行：拿页面（返回soup或None）
if soup is not None:                                           # 判断：请求成功才继续
    books = lib.parse_book_list(soup)
    info=lib.parse_author_info(books[0]['作者信息'])
    lib.save_to_csv(books, "douban_books.csv")
    print(f"第一本{info['作者']}，出版社{info['出版社']},出版时间{info['出版年']}")# 第3行：保存成CSV

# 说明：
# 1. 以前写爬虫，请求、解析、保存的代码全堆在主程序里，又长又乱
# 2. 现在逻辑都被封装进工具库的3个函数，主程序只需要"调用-调用-调用"
# 3. 想爬完整250本？去 day17_spider_full.py 看翻页版本，封装的函数完全复用
