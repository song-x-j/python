# day18_regex_scene.py
# 主线案例2：常用正则场景——数字、邮箱、URL、价格、日期提取
# 教材对应：《Python3网络爬虫开发实战》正则表达式章节
# 用法：直接运行

import re  # 正则库

# 一段模拟爬到的混合文本（真实爬虫常拿到这种杂乱的字符串）
text = """
订单号：20261018
商品价格：￥45.50，原价￥89.00
客服邮箱：service@shop.com
官网：https://www.shop.com/goods/123
日期：2026-10-18 16:30
"""

# ---------- 场景1：提取所有数字 ----------
nums = re.findall(r"\d+", text)   # \d+：连续数字串
print("所有数字：", nums)

# ---------- 场景2：提取邮箱 ----------
# 邮箱格式：字母数字._%+- 开头，@，再域名，最后.后缀（至少2位字母）
emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
print("邮箱：", emails)

# ---------- 场景3：提取URL ----------
# https?:// 表示http://或https://，\S+表示后面连续非空白字符
urls = re.findall(r"https?://\S+", text)
print("网址：", urls)

# ---------- 场景4：提取价格（￥开头+数字+小数点） ----------
prices = re.findall(r"￥(\d+\.\d{2})", text)   # ()是分组：只取括号里的内容
print("价格：", prices)

# ---------- 场景5：提取日期（2026-10-18格式） ----------
dates = re.findall(r"\d{4}-\d{2}-\d{2}", text)  # 4位-2位-2位
print("日期：", dates)

# ---------- 场景6：分组提取（重点） ----------
# 把日期拆成年、月、日三部分
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)  # 3个()就是3个分组
if m:
    print("年：", m.group(1))   # group(1)：第1个括号的内容
    print("月：", m.group(2))   # group(2)：第2个括号
    print("日：", m.group(3))   # group(3)：第3个括号
