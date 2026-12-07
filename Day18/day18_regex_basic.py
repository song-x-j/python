# day18_regex_basic.py
# 主线案例1：正则表达式基础——元字符、匹配、提取
# 教材对应：《Python3网络爬虫开发实战》正则表达式章节
# 用法：直接运行，看每个正则的输出

import re  # re：Python的正则库，专门做文本模式匹配

# ---------- 1. re.findall：找出所有匹配 ----------
# 场景：从一段话里把所有电话号码抓出来
text = "我的手机是13812345678，办公室电话0531-88886666，家里座机0531-1234567"
# r"\d{11}"：\d表示数字，{11}表示连续11个；r""表示原始字符串，防止\被转义
phones = re.findall(r"\d{11}", text)
print("11位手机号：", phones)  # 只匹配11位数字的

# ---------- 2. re.match：从开头匹配 ----------
# 场景：判断字符串是否以某内容开头
s = "Python3.12 是最新版本"
m = re.match(r"Python", s)   # match只从开头找
if m:
    print("match到了：", m.group())  # .group()取匹配到的内容
else:
    print("开头不匹配")

# ---------- 3. re.search：全文找第一个 ----------
# 场景：不管在哪，只要出现过就找出来（只找第一个）
s2 = "我学过Python，也学过Java"
m2 = re.search(r"Java", s2)  # search在全文找第一个匹配
print("search找到：", m2.group() if m2 else "没找到")

# ---------- 4. 常用元字符一览 ----------
# \d 数字   \w 字母数字下划线   \s 空白   . 任意字符   ^ 开头   $ 结尾
test = "abc123_ 你好"
print("找出所有单词字符：", re.findall(r"\w", test))   # 字母数字下划线
print("找出所有空白：", re.findall(r"\s", test))       # 空格
print("找出所有数字：", re.findall(r"\d", test))       # 数字

# ---------- 5. 量词：控制出现次数 ----------
# * 0次或多次   + 1次或多次   ? 0次或1次   {n} 恰好n次   {n,m} n到m次
nums = "电话：138，分机：12345"
print("3位数字：", re.findall(r"\d{3}", nums))          # 恰好3位
print("3~5位数字：", re.findall(r"\d{3,5}", nums))      # 3到5位
print("1个以上数字：", re.findall(r"\d+", nums))        # +表示1个或多个
