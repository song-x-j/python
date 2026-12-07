# 引入模块：tkinter=窗口库，random=随机，time=时间，sys=系统，math=数学
# 用法：tkinter 是 Python 自带的，不用安装
import tkinter as tk, random, time, sys, math

# 这行是：两个列表，用来存"心形窗口"和"满屏便签窗口"
# 用法：h 存爱心，a 存便签
h, a = [], []

# 这行是：便签上随机显示的文字池（列表）
# 用法：random.choice(t) 从里面随机挑一句
t = ["", "好好爱自己", "好好吃饭", "保持心态", "我生气了", "躺平材料"]

# 这行是：便签的背景颜色池（随机挑一个）
c = ["pink", "lightblue", "lightgreen", "lemonchiffon", "hotpink", "skyblue"]


# 这行是：定义函数 g，算出爱心形状的 n 个坐标点
# 参数：n=点的数量，w=屏幕宽，h=屏幕高
def g(n, w, h):
    p = []  # 这行是：用来装坐标点的空列表
    for i in range(n):  # 这行是：循环 n 次，生成 n 个点
        # 这行是：角度从0转到360度（转一整圈）
        th = i / n * 2 * math.pi
        # 这两行是：爱心曲线的数学公式（参数方程）
        x = 16 * math.sin(th) ** 3
        y = 13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th)
        # 这两行是：把数学坐标放大20倍，再移到屏幕中间
        sx = int(w / 2 + x * 20 - 50)
        sy = int(h / 2 - y * 20 - 80)
        # 这行是：防止坐标超出屏幕
        p.append((max(0, min(sx, w - 150)), max(0, min(sy, h - 60))))
    return p  # 这行是：把全部坐标返回


# 这行是：定义函数 wx，创建一个彩色便签小窗口
# 参数：x,y=窗口位置，tip=指定文字，is_h=区分阶段用
def wx(x, y, tip=None, is_h=True):
    w = tk.Toplevel()  # 这行是：创建一个独立小窗口
    w.geometry(f"150x80+{x}+{y}")  # 这行是：设置窗口大小和位置
    w.title("")  # 这行是：窗口标题设为空
    w.attributes('-topmost', 1)  # 这行是：窗口永远置顶
    # 这行是：在窗口里放一行彩色文字
    tk.Label(w, text=tip or random.choice(t), bg=random.choice(c),
             font=('', 14), width=20, height=1).pack()
    # 这行是：绑定空格键——按空格就关掉所有窗口并退出
    w.bind('<space>', lambda e: [_.destroy() for _ in h + a] or sys.exit())
    return w  # 这行是：返回这个窗口


# 这行是：定义主函数（整个效果的流程）
def w():
    r = tk.Tk()  # 这行是：创建主窗口（隐形管理用）
    r.withdraw()  # 这行是：把主窗口藏起来
    sw, sh = r.winfo_screenwidth(), r.winfo_screenheight()  # 这行是：获取屏幕宽高
    n = 100  # 这行是：爱心用100个点组成
    # 这行是：第一阶段——按爱心形状依次弹出100个窗口
    for i, (x, y) in enumerate(g(n, sw, sh)):
        # 这行是：最后一个窗口显示"好好爱自己"，其他随机文字
        w = wx(x, y, "好好爱自己" if i == n - 1 else None)
        h.append(w)  # 这行是：记入心形窗口列表
        r.update()  # 这行是：刷新界面让窗口显示出来
        time.sleep(0.01)  # 这行是：停0.01秒，形成"依次弹出"动画
    time.sleep(1)  # 这行是：爱心完整保持1秒
    # 这行是：关掉所有心形窗口（列表推导式！你刚学的）
    [_.destroy() for _ in h if isinstance(_, tk.Toplevel) and _.win.o_exists()]
    # 这行是：第二阶段——满屏随机便签
    for _ in range(sw // 150 * sh // 40 + 50):
        x, y = random.randint(0, sw - 150), random.randint(0, sh - 60)
        w = wx(x, y, is_h=False)  # 这行是：创建便签
        a.append(w)  # 这行是：记入便签列表
        r.update()  # 这行是：刷新
        time.sleep(0.005)  # 这行是：快速弹出
    time.sleep(10)  # 这行是：满屏便签展示10秒
    # 这行是：然后逐个关掉便签（慢慢消失效果）
    total_time = 1.0
    num_windows = len(a)
    if num_windows > 0:
        interval = total_time / num_windows
        for window in a:
            if isinstance(window, tk.Toplevel) and window.winfo_exists():
                window.destroy()  # 这行是：关掉一个窗口
            r.update()
            time.sleep(interval)  # 这行是：停一下再关下一个
    r.mainloop()  # 这行是：进入事件循环


# 这行是：只有直接运行本文件才启动
if __name__ == "__main__":
    w()
