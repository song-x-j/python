# day19_json_rw.py
# 主线案例2：JSON 格式读写——爬虫与数据分析最常用的数据交换格式
# 教材对应：《利用Python进行数据分析》JSON数据
# 用法：直接运行（不需要联网）

import json  # json：Python内置的JSON处理库

# ---------- 1. 什么是JSON ----------
# JSON是一种通用文本格式，爬虫拿到的数据、API返回的数据基本都是JSON
# 长得和Python的字典/列表几乎一样，但键必须是字符串、且只能用双引号

# ---------- 2. Python对象 → JSON字符串（序列化） ----------
book = {                      # 一个图书字典（Python对象）
    "title": "活着",           # 书名
    "author": "余华",          # 作者
    "score": 9.3,             # 评分
    "tags": ["文学", "小说"],  # 标签（列表）
}
json_str = json.dumps(book, ensure_ascii=False)  # dumps：转成JSON字符串；ensure_ascii=False让中文正常显示
print("JSON字符串：", json_str)

# ---------- 3. JSON字符串 → Python对象（反序列化） ----------
back = json.loads(json_str)   # loads：把JSON字符串还原成Python字典
print("还原后的字典：", back)
print("还原后取书名：", back["title"])  # 还原后就能正常用字典操作了

# ---------- 4. 保存到文件：json.dump ----------
# 场景：爬虫把结果存成JSON文件（比CSV能存嵌套结构）
with open("books.json", "w", encoding="utf-8") as f:  # 打开文件准备写
    json.dump(book, f, ensure_ascii=False, indent=2)  # dump：直接写入文件；indent=2让内容有缩进、方便人看

# ---------- 5. 从文件读取：json.load ----------
# 场景：下次运行程序，直接读回上次存的数据
with open("books.json", "r", encoding="utf-8") as f:  # 打开文件准备读
    loaded = json.load(f)     # load：从文件读JSON并还原成字典
print("从文件读回：", loaded)

# ---------- 6. 实战场景：批量保存爬虫结果 ----------
# 模拟爬到的5本书，一次性存成JSON列表
books_list = []               # 空列表存多本书
for i in range(5):            # 循环5次
    books_list.append({       # 每本书一个字典
        "title": f"测试书{i}",  # 书名（示例数据）
        "score": 9.0 + i * 0.1,  # 评分
    })
with open("books_list.json", "w", encoding="utf-8") as f:  # 写文件
    json.dump(books_list, f, ensure_ascii=False, indent=2)  # 列表也能直接存JSON
print("5本书已存到 books_list.json")
