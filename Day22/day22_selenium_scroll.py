# -*- coding: utf-8 -*-
# ========== Day22 爬虫主线案例2：自动滚动，抓取"下滑加载"的动态内容 ==========
# 教材对应：《Python3网络爬虫开发实战》"Selenium 动态页面抓取"
# 目的：很多网站评论区/商品列表是"滚到底才加载新内容"（懒加载），
#       requests 只能拿到第一批。Selenium 可以模拟"滚轮往下滚"，
#       每滚一次页面就多一批内容——今天把"滚到底拿全"学会
# 当日验收标准：滚到底，把动态加载的评论全部收集到（一条不少）

import os                                     # 路径库（定位同目录文件）
import time                                   # 时间库（等页面加载要sleep）
from selenium import webdriver                # Selenium 主库
from selenium.webdriver.common.by import By   # 定位方式
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# ---------- 第0步：先造一个"会下滑加载"的本地网页 ----------
# 为什么用本地网页：真实网站的评论区常要登录/反爬强，容易跑失败；
# 这个 demo 网页的行为和真实懒加载 100% 一样（JS 滚动到哪加载到哪），
# 学会后把 URL 换成真实网站就行（代码里标了位置）
def build_demo_page():
    """在Day22目录生成 demo_comment.html：60条评论，分6批JS动态插入"""
    html = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>评论区Demo</title></head>
<body style="font-family:微软雅黑;max-width:600px;margin:auto">
<h2>帖子标题：今天学到了什么？</h2>
<div id="comments"></div>   <!-- 评论都插进这个容器 -->
<script>
// JS代码：模拟"下滑加载"——窗口滚到底部就再插入10条
var n = 0;                    // 已插入条数
function addMore() {
    var box = document.getElementById("comments");
    for (var i = 0; i < 10; i++) {            // 一次插10条
        n++;
        var p = document.createElement("p");  // 造一个<p>段落
        p.textContent = "评论 " + n + "：学爬虫真有意思，第" + n + "条！";
        box.appendChild(p);                    // 插进评论区
    }
    // 留出"底部哨兵"：这个元素滚到可见 = 该加载下一批了
    var sentinel = document.getElementById("sentinel");
    sentinel.scrollIntoView();
}
// 先插第一批
addMore();
// 监听滚动：每当"哨兵"进入视野，就再插一批（等200ms模拟网络延迟）
window.addEventListener("scroll", function() {
    var s = document.getElementById("sentinel");
    var r = s.getBoundingClientRect();
    if (r.top < window.innerHeight) {
        setTimeout(addMore, 200);
    }
});
// 占位哨兵（始终留在页面底部）
document.body.insertAdjacentHTML("beforeend",
    '<div id="sentinel" style="height:2px"></div>');
</script></body></html>"""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_comment.html")
    # os.path.dirname(__file__) = 当前这个.py文件所在的文件夹（Day22）
    # os.path.join = 拼路径（跨系统自动处理斜杠）
    with open(path, "w", encoding="utf-8") as f:   # 写文件
        f.write(html)
    print("📄 demo网页已生成:", path)
    return path

# ---------- 第1步：启动浏览器（和案例1一样的固定模板） ----------
def start_browser():
    options = Options()
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)
    return driver

# ---------- 第2步：核心——滚动加载循环 ----------
def scroll_collect(driver, page_path):
    """打开页面→循环滚动→每次都收集当前所有评论→直到条数不再变"""
    driver.get("file:///" + page_path)             # 打开本地文件（file://协议）
    time.sleep(1)                                   # 等第一批JS执行完

    box = driver.find_element(By.ID, "comments")    # 评论区容器
    last_count = 0                                  # 上一轮条数
    round_no = 0                                    # 滚动轮数计数

    while True:
        # 关键1：用JS滚到底（execute_script = 在页面里执行一段JavaScript）
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        # scrollTo(0, 高度) = 滚到(横向0, 纵向页面最底部) → 触发"加载下一批"
        time.sleep(1)                               # 等新评论渲染出来（懒加载都要等）

        # 关键2：收集当前全部评论（find_elements复数=找一堆）
        items = box.find_elements(By.TAG_NAME, "p")   # 容器里所有<p>标签
        count = len(items)                            # 数一下有几条
        round_no += 1
        print(f"第{round_no}轮滚动：当前共 {count} 条评论（上次{last_count}）")

        # 关键3：条数不再增加 = 到底了，结束循环
        if count == last_count:
            break
        last_count = count                          # 记录本轮条数，下轮比较

    # 全部收集完成：打印最后5条验证内容完整
    print("\n🎉 滚动结束，共收集", count, "条评论")
    print("最后3条：")
    for p in items[-3:]:
        print("  ", p.text)                         # .text = 元素里的可见文字
    return items

# ---------- 主程序 ----------
if __name__ == "__main__":
    print("=" * 50)
    print("Day22 爬虫案例2：自动滚动加载")
    print("=" * 50)
    page = build_demo_page()                        # 第0步：造demo网页
    driver = start_browser()                        # 第1步：启动Edge
    try:
        scroll_collect(driver, page)                # 第2步：滚动收集全部评论
        # 想试真实网站？把上面一行换成：
        # scroll_collect(driver, "https://你的目标网站URL")
        # 并把第2步里的 box 定位改成目标网站的评论区选择器即可
    finally:
        driver.quit()                               # finally=无论成没成都要关浏览器
        print("🛑 浏览器已关闭")
    print("\n✅ 案例2完成：动态加载内容 = 滚到底 + 等到位 + 收集，三步闭环！")
