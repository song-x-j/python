from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import  Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
def start_browser():
    options=Options()
    options.add_argument("--disable-gpu")
    options.add_argument('--windows-size=1280,800')
    service=Service(EdgeChromiumDriverManager().install())
    driver=webdriver.Edge(service=service,options=options)
    print('edge已启动')
    return driver
def open_page(driver):
    driver.get('http://www.baidu.com')
    print(driver.title)
    print(driver.current_url)
    return driver