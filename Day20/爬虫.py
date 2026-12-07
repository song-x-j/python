# # ========== Day20 作业 类别2：
# import sqlite3                          # 导入sqlite3模块（Python内置的数据库工具）
# import time                            # 导入time模块（用来计时的）
#
# # ---- 第1步：造10000条完整假数据（每行 = 书名+作者+评分 三元组）----
# data = []                              # 建一个空列表，准备装10000条数据
# for i in range(10000):                 # range(10000) 生成0~9999，正好10000个
#     score = round(8 + i / 1000, 1)     # 造一个评分：8.0起，每本+0.001，保留1位小数（随便造的）
#     data.append((f'书{i}', f'作者{i}', score))   # 拼成三元组(书名,作者,评分)塞进列表
#
# # ---- 第2步：连接数据库（测试库，用绝对路径防止"文件跑丢"）----
# conn = sqlite3.connect(r'D:\pythonProject\Day20\batch_test.db')   # 连接（没有就自动创建）这个库
# cur = conn.cursor()                    # 创建游标（数据库的"遥控器"，所有操作都靠它）
#
# # ---- 第3步：建表（先搭好房子，才能搬数据）----
# cur.execute("DROP TABLE IF EXISTS books")            # 删掉旧表（保证每次重跑都是干净环境）
# cur.execute("CREATE TABLE IF NOT EXISTS books (title TEXT, author TEXT, score REAL)")  # 建表
#
# # ---- 第4步：方式A = 单条循环插入（一条一条execute）----
# t1 = time.time()                       # 记下开始时间（秒）
# for row in data:                       # 遍历10000条数据，每次拿一行
#     cur.execute("INSERT INTO books VALUES (?, ?, ?)", row)   # 把这一行插进表（?是占位符，row是值）
# conn.commit()                          # 统一提交！（关键：插完10000条才commit一次，不然慢得离谱）
# t2 = time.time()                       # 记下结束时间
# print(f"A. 单条循环插入耗时: {t2 - t1:.4f} 秒")        # 打印A方式耗时（保留4位小数）
#
# # ---- 第5步：清空表，再测方式B（保证两种方式插的是同样多的数据）----
# cur.execute("DROP TABLE IF EXISTS books")            # 删表（注意：是 DROP TABLE 单数，不是tables！）
# cur.execute("CREATE TABLE IF NOT EXISTS books (title TEXT, author TEXT, score REAL)")  # 重建表
#
# # ---- 第6步：方式B = executemany 批量插入（一句话插10000条）----
# t3 = time.time()                       # 记下开始时间
# cur.executemany("INSERT INTO books VALUES (?, ?, ?)", data)   # 批量：同一句话执行10000次，data每一行换一组参数
# conn.commit()                          # 提交
# t4 = time.time()                       # 记下结束时间
# print(f"B. executemany批量耗时: {t4 - t3:.4f} 秒")      # 打印B方式耗时
#
# # ---- 第7步：算差距倍数并收尾 ----
# times_a = t2 - t1                      # A方式总耗时
# times_b = t4 - t3                      # B方式总耗时
# print(f"批量比单条快 {times_a / times_b:.1f} 倍")       # 倍数 = A耗时 ÷ B耗时（数字越大越快）
# cur.close()                            # 关闭游标
# conn.close()                           # 关闭连接（真实项目规范：用完必须关）
#作业一
# import sqlite3
# import csv
# import re
# data=[]
# conn=sqlite3.connect('s4.db')
# cor=conn.cursor()
# cor.execute("drop table if exists books")
# cor.execute('create table if not exists books(title text, author text,score real,year integer)')
# with open('douban_top250.csv',newline='',encoding='utf-8')as f:
#     r=csv.reader(f)
#     for i in r:
#         title,author,score=i[0],i[1],i[2]
#         match=re.search(r'\d{4}',i[1])
#         year=int(match.group()) if match else 0
#         data.append((title,author,score,year))
# cor.executemany('insert into books(?,?,?,?)',data)
# conn.commit()
# cor.execute("select year ,title from books order by year desc limit 5")
# print(cor.fetchone()[0])

import sqlite3
conn=sqlite3.connect('3.db')
cor=conn.cursor()
cor.execute("drop table if exists books")            # 保幂等：每次重跑先清库，防止旧数据残留
cor.execute(""" create table if not exists books(
title text primary key,author text,score real)
""")
def outsert_books(title,author,score):
    cor.execute("""INSERT INTO books(title ,author ,score) values(?,?,?)
    ON CONFLICT (title) DO UPDATE set score=excluded.score,author=excluded.author""",
                (title,author,score))
print('第一次爬取')
outsert_books("红楼梦","曹雪芹",9.7)
outsert_books("活着",'余华',9.3)
outsert_books('三体',"刘慈欣",9.5)
conn.commit()
cor.execute("select count(*) from books ")
print(cor.fetchone()[0])
cor.execute('SELECT * FROM BOOKS')
print(cor.fetchall())
print('第二次爬取')
outsert_books("红楼梦","曹雪芹",9.8)
outsert_books("活着",'余华',9.3)
outsert_books('三体',"刘慈欣",9.5)
outsert_books('老傻逼','zhl',8.6)
conn.commit()
cor.execute('select count(*) from books')
num=cor.fetchone()[0]
print(num)

cor.execute('select * from books')
all=cor.fetchall()
print(all)
import requests
