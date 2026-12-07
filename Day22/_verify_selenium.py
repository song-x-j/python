# -*- coding: utf-8 -*-
# 临时验证脚本：验证 Edge 驱动 + Selenium 链路可用（无头模式，不弹窗）
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
service = Service(EdgeChromiumDriverManager().install())
driver = webdriver.Edge(service=service, options=options)
driver.get("https://www.baidu.com")
print("TITLE:", driver.title)
print("URL:", driver.current_url)
driver.quit()
print("SELENIUM_OK")
