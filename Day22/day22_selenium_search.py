# -*- coding: utf-8 -*-
# ========== Day22 爬虫主线案例3：模拟搜索（输入关键词 → 拿结果列表） ==========
# 教材对应：《Python3网络爬虫开发实战》"Selenium 模拟操作"
# 目的：把前两天的"元素定位"和"滚动"串起来，完成一个真实小任务：
#       打开百度 → 在搜索框输入"Python 爬虫" → 回车 → 收集搜索结果标题
# 当日验收标准：程序自动搜出关键词，并打印前10条搜索结果标题

import time                                   # 时间库（等待用）
from selenium import webdriver                # Selenium 主库
from selenium.webdriver.common.by import By   # 定位方式
from selenium.webdriver.common.keys import Keys   # 键盘按键（回车用 Keys.ENTER）
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# ---------- 第1步：启动浏览器（固定模板） ----------
def start_browser():
    options = Options()
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    # 学习阶段别开无头模式：能看到浏览器自己打字搜索，很有成就感
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)
    return driver

# ---------- 第2步：输入关键词并回车 ----------
def search(driver, keyword):
    """定位搜索框 → send_keys打字 → 按回车 → 等结果页加载"""
    driver.get("https://www.baidu.com")             # 打开百度
    box = driver.find_element(By.ID, "kw")          # 搜索框 id="kw"
    box.clear()                                     # clear()：清空输入框（防残留文字）
    box.send_keys(keyword)                          # send_keys(文本)：像键盘一样打字
    print(f"⌨️ 已输入关键词：{keyword}")
    time.sleep(0.5)                                 # 停一下让输入稳定

    box.send_keys(Keys.ENTER)                       # 按回车键提交搜索
    # Keys.ENTER = 键盘的回车键；也可以改成找到"百度一下"按钮再 .click()
    time.sleep(3)                                   # 关键：等搜索结果页渲染（网络要时间）
    print("🔗 当前URL:", driver.current_url)          # 应变成百度搜索结果页地址
    return driver

# ---------- 第3步：收集结果标题 ----------
def collect_results(driver, top_n=10):
    """抓取搜索结果：标题是 h3 标签里的链接，取前top_n条"""
    results = driver.find_elements(By.XPATH, '//div[@id="content_left"]//h3')
    # //div[@id="content_left"] = 左侧结果容器
    # //h3 = 容器内所有 h3 标题标签（百度每条结果标题都是h3）
    print(f"🔍 共找到 {len(results)} 条结果，打印前{top_n}条：")
    for i, h in enumerate(results[:top_n], start=1):
        # enumerate(列表, start=1)：边数数边取元素，从1开始编号
        title = h.text                              # .text = 标题文字
        if title:                                   # 过滤空标题（有的h3是空的）
            print(f"  {i:2d}. {title}")
    return results

# ---------- 第4步：收尾 ----------
def close_browser(driver):
    time.sleep(2)                                   # 停2秒看效果
    driver.quit()
    print("🛑 浏览器已关闭")

# ---------- 主程序 ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 爬虫案例3：模拟搜索")
    print("=" * 50)
    keyword = "Python 爬虫"                          # 要搜的关键词（想改随便改）
    driver = start_browser()                         # 启动Edge
    try:
        driver = search(driver, keyword)             # 输入+回车
        collect_results(driver, top_n=10)            # 收集结果
    finally:
        close_browser(driver)                        # 关浏览器（异常也关）
    print("\n✅ 案例3完成：定位 → 输入 → 回车 → 收集，Selenium 四连招你会了！")
