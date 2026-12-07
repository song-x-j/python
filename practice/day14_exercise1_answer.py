# -*- coding: utf-8 -*-
# Day14 练习题参考答案（做完自己的再看！）
# 练习1：正则清洗客服工单数据

import re

text = """
工单ORD2024001：客户张三 13812345678 反馈手机¥2999屏幕碎裂，联系邮箱 zhangsan@qq.com
工单ORD2024002：李四 15998765432 投诉耳机¥199音质差，备用邮箱 lisi_2024@163.com
工单ORD2024003：王五 13611112222 咨询充电器¥66能否退货，邮箱 wang@gmail.com
工单ORD2024004：赵六 18800001111 报修电脑¥5999，邮箱 zhaoliu@126.com
"""

# 1. 手机号：11位数字
phones = re.findall(r"\d{11}", text)

# 2. 邮箱：用[a-zA-Z0-9_.]避免吞中文
emails = re.findall(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9_]+\.[a-zA-Z]+", text)

# 3. 订单号：ORD后面跟数字，\d+是一个或多个数字
orders = re.findall(r"ORD\d+", text)

# 4. 价格：¥后面跟数字，括号分组只要数字
prices = re.findall(r"¥(\d+)", text)

print(f"手机号：{phones}")
print(f"邮箱：{emails}")
print(f"订单号：{orders}")
print(f"价格：{prices}")
