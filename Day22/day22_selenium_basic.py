# -*- coding: utf-8 -*-
# ========== Day22 爬虫主线案例1：Selenium 基础（启动浏览器 + 元素定位） ==========
# 教材对应：《Python3网络爬虫开发实战》"Selenium的使用"章节
# 目的：requests 只能拿到"网页源码"，遇到 JS 动态加载就废。
#       Selenium = 直接遥控一个真浏览器（你的电脑装的是 Edge），
#       像人一样打开网页、找元素、点击输入——网站看不出你是程序
# 当日验收标准：成功用代码打开 Edge 访问百度，并定位到搜索框

# 环境说明：你电脑没装 Chrome，但有 Edge（Windows自带）。
#           下面用 Edge + webdriver-manager（自动帮你下载匹配的驱动，首次运行稍慢）

# ---------- 第0步：import ----------
from selenium import webdriver                    # Selenium 主库（遥控浏览器）
from selenium.webdriver.common.by import By       # By：告诉程序"用什么方式找元素"
from selenium.webdriver.edge.options import Options   # Edge 的配置对象（无头模式等）
from selenium.webdriver.edge.service import Service    # Service：管理驱动进程
from webdriver_manager.microsoft import EdgeChromiumDriverManager  # 自动装驱动

# ---------- 第1步：启动浏览器（固定模板，背下来） ----------
def start_browser():
    """创建一个 Edge 浏览器实例，返回 driver（遥控器）"""
    options = Options()                            # 新建配置对象
    # 想不弹窗（后台跑）就取消注释下一行；学习阶段建议弹出来看效果
    # options.add_argument("--headless")           # 无头模式：浏览器不显示窗口
    options.add_argument("--disable-gpu")          # 关闭GPU加速，减少兼容问题
    options.add_argument("--window-size=1280,800") # 窗口大小，保证页面元素正常显示

    # Service(驱动路径) + EdgeChromiumDriverManager().install()：
    #   自动检测你的Edge版本 → 去微软官网下载匹配驱动 → 缓存到本机（只下这一次）
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)
    # webdriver.Edge(...) = 真正把浏览器打开，返回"遥控器"driver
    print("🚀 Edge 已启动")
    return driver

# ---------- 第2步：访问网页 + 基本属性 ----------
def open_page(driver):
    """driver.get 打开网址，看标题和当前URL"""
    driver.get("https://www.baidu.com")            # get(网址)：像在地址栏回车
    print("📄 网页标题:", driver.title)             # .title = 浏览器标签页上的标题
    print("🔗 当前URL:", driver.current_url)        # .current_url = 跳转后的地址
    return driver

# ---------- 第3步：元素定位（爬虫控制页面的核心技能） ----------
def locate_elements(driver):
    """用4种方式找到百度搜索框（id=kw），返回元素对象"""
    print("\n🔍 开始定位搜索框：")

    # 方式1：按 id 找（最快最稳，HTML里id唯一）——百度搜索框id="kw"
    box1 = driver.find_element(By.ID, "kw")
    print("方式1 By.ID →", box1.get_attribute("id"))   # get_attribute=取HTML属性

    # 方式2：按 class 找（一类的元素）——百度搜索框class="s_ipt"
    box2 = driver.find_element(By.CLASS_NAME, "s_ipt")
    print("方式2 By.CLASS_NAME →", box2.get_attribute("class"))

    # 方式3：按标签名找（找第一个这种标签）
    # 百度首页第一个<input>不一定是搜索框，这里演示语法
    tag = driver.find_element(By.TAG_NAME, "input")
    print("方式3 By.TAG_NAME →", tag.get_attribute("type"))

    # 方式4：XPath（最万能：按路径/属性组合定位，CSS选择器也行）
    box4 = driver.find_element(By.XPATH, '//input[@id="kw"]')
    # //input  = 任意位置找input标签；[@id="kw"] = 且id属性等于kw
    print("方式4 By.XPATH →", box4.get_attribute("placeholder"))
    # placeholder = 输入框里的灰色提示文字（"请输入关键词"）

    # 元素常用属性：
    print("\n搜索框是否可见:", box1.is_displayed())   # is_displayed()=在不在屏幕上
    print("搜索框是否可用:", box1.is_enabled())       # is_enabled()=能不能打字
    return box1

# ---------- 第4步：收尾（用完必须关浏览器，不然一堆Edge挂着） ----------
def close_browser(driver):
    """driver.quit 关闭浏览器并释放驱动"""
    import time
    time.sleep(2)                                  # 停2秒让你亲眼看看浏览器
    driver.quit()                                  # quit()：全关（close()只关当前标签页）
    print("🛑 浏览器已关闭")

# ---------- 主程序 ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 爬虫案例1：Selenium 基础")
    print("=" * 50)
    driver = start_browser()                       # 第1步：启动Edge
    open_page(driver)                              # 第2步：打开百度
    box = locate_elements(driver)                  # 第3步：找搜索框
    close_browser(driver)                          # 第4步：关闭
    print("\n✅ 案例1完成：你已经能遥控真实浏览器了！")
