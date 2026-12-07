# ============================================
# Day23 MySQL案例1：Python连接MySQL + 增删改查
# 先装库：pip install pymysql
# ============================================

import pymysql  # Python连MySQL的库


def connect_mysql():
    """
    连接MySQL数据库
    比喻：pymysql就是Python和MySQL之间的电话线，打过去就能说话
    """

    # 1. 建立连接：填刚才DataGrip里那套信息
    conn = pymysql.connect(
        host="localhost",      # 本机
        port=3306,             # 端口
        user="root",           # 用户名
        password="root123456", # 密码
        database="day23",       # 连day23这个库
        charset="utf8mb4"      # 中文编码
    )

    # 2. 创建游标：执行SQL的"手"
    cursor = conn.cursor()

    # 3. 执行SQL：查所有学生
    cursor.execute("SELECT * FROM student")
    result = cursor.fetchall()  # 拿全部结果
    print("=== student表所有数据 ===")
    for row in result:
        print(row)

    # 4. 插入一条新数据
    cursor.execute("INSERT INTO student (name, age, score) VALUES (%s, %s, %s)",
                   ("钱七", 20, 95.0))
    conn.commit()  # 必须提交，数据才真的写进去

    # 5. 关闭连接
    cursor.close()
    conn.close()
    print("\n操作完成！")


# 程序入口
if __name__ == "__main__":
    connect_mysql()
