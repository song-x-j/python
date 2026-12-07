# Day19 练习题（4个类别，做完发我检查）

## 类别1：大文件读取题
用分块/逐行方式写代码：
1. 读 `D:\pythonProject\douban_books.csv`（你之前爬的豆瓣图书CSV），**逐行**读取，统计总行数（去掉表头行）
2. 找出 CSV 里评分最高的一本书（提示：行里按逗号拆，评分是第几列以你的文件为准，打印出来看看再定）
3. 如果 CSV 不存在，就自己生成一个 1000 行的测试文件，再逐行统计

## 类别2：JSON 读写题
1. 把你自己练习4 的 `parse_author_info` 结果（作者/出版社/年份字典）用 `json.dump` 存成 `book_info.json`
2. 再写一段代码用 `json.load` 读回来，打印出版社
3. 观察生成的 JSON 文件内容，说说 `indent=2` 和不加 indent 的区别（回答文字即可）

## 类别3：配置管理题
1. 运行一次 `day19_config.py` 生成 `config.json`，然后**打开文件看看内容结构**
2. 写一个函数 `load_retry()`：从 config.json 里读取 `retry` 的值（重试次数），返回它
3. 把 config.json 里的 `timeout` 改成 15，再用代码读出来验证（配置改了，代码不用改——这就是配置文件的好处）

## 类别4：Session 综合题
改造 `day19_spider_session.py`：
1. 用 Session 连续爬豆瓣 Top250 的**前 3 页**（start=0, 25, 50），每页打印状态码和书数量（提示：`len(soup.find_all("tr", class_="item"))`）
2. 对比：用普通 `requests.get` 同样爬 3 页，统计两种方式各自的总耗时（提示：`import time`，`time.time()` 记开始和结束时间）
3. 结论回答：Session 方式更快吗？为什么？

---
**提示**：类别 4 的"Session 更快"原因：连接复用（同一连接发多次请求）+ 请求头只需设置一次。跑完对比数据说话。
