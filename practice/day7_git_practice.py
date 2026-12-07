# -*- coding: utf-8 -*-
"""
Day 7 补充 · Git 复习脚本（每行注释版）
用途：运行本脚本，自动演示 Git 的完整操作流程，边看输出边理解每个命令
运行方式：PyCharm 右键 -> Run
前置：Git 已安装（C:\Program Files\Git\cmd\git.exe）
"""

# 这行是：导入 subprocess 模块（用来在 Python 里执行外部命令，比如 git）
# 用法：import subprocess 后，用 subprocess.run() 执行命令
import subprocess

# 这行是：导入 os 模块（用来切换工作目录）
# 用法：os.chdir(路径) 可以"进入"某个文件夹，之后命令都在那里执行
import os

# 这行是：定义 git 程序的完整路径
# 用法：Windows 上 git.exe 在 C:\Program Files\Git\cmd\ 里；写全路径避免"找不到命令"
GIT = r"C:\Program Files\Git\cmd\git.exe"

# 这行是：把工作目录切到你的练习文件夹
# 用法：os.chdir() 括号里写路径，命令都在这个文件夹里操作
os.chdir(r"D:\pythonProject\practice")

# 这行是：定义一个小函数 run_git，专门用来执行 git 命令
# 用法：def 函数名(参数)：以后想执行 git 命令就调用 run_git(["status"])
def run_git(args):
    # 这行是：执行 git 命令，并把输出存到 p 里
    # 用法：subprocess.run([程序, 参数...], capture_output=True 是"把输出抓住"的意思)
    p = subprocess.run([GIT] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=30)
    # 这行是：把命令的标准输出打印出来（让用户看到 git 说了什么）
    # 用法：print() 输出到屏幕；.strip() 去掉首尾多余空白
    print(p.stdout.strip())
    # 这行是：如果有错误信息也打印出来
    # 用法：stderr 是"错误输出通道"；[:300] 只取前300个字符防止刷屏
    if p.stderr.strip():
        print("提示:", p.stderr.strip()[:300])
    # 这行是：把退出码返回给调用者
    # 用法：return 返回值；0 代表成功，非 0 代表出错
    return p.returncode

# 这行是：打印分隔线，让输出更清晰
# 用法：print("文字") 输出一行字；"=" * 40 是重复 40 个等号
print("=" * 40)
print("Git 复习开始！共 6 步，带你走一遍完整流程")
print("=" * 40)

# ============================================================
# 第 1 步：git status —— 查看当前状态（天天用）
# ============================================================
print("\n【第 1 步】git status：看看现在哪些文件有改动、哪些还没存档")
print("（含义：status = 状态。它告诉你：工作区 vs 版本库 差了哪些东西）")
# 这行是：执行 git status 命令
# 用法：run_git(["status"]) → 等价于在终端敲 git status
run_git(["status"])

# ============================================================
# 第 2 步：git add —— 把文件放进暂存区（购物车）
# ============================================================
print("\n【第 2 步】git add .：把当前文件夹所有文件放进暂存区")
print("（含义：add = 添加。. 代表『当前文件夹里所有文件』）")
# 这行是：执行 git add 命令，. 表示全部文件
# 用法：git add . 是最常用写法；也可以 git add 指定文件名
run_git(["add", "."])

# ============================================================
# 第 3 步：git commit —— 正式存档（保险柜）
# ============================================================
print("\n【第 3 步】git commit：正式存档，相当于拍一张『快照』")
print("（含义：commit = 提交/存档。-m 后面写这次改了什么）")
# 这行是：执行 git commit，-m 后面是存档说明
# 用法：commit -m "说明文字"，说明要写清楚这次改了什么
run_git(["commit", "-m", "Day7 Git复习脚本：自动演示git流程"])

# ============================================================
# 第 4 步：git log --oneline —— 看存档历史
# ============================================================
print("\n【第 4 步】git log --oneline：查看所有存档记录")
print("（含义：log = 日志/记录。--oneline 是『只显示一行』的简略模式）")
# 这行是：执行 git log 命令查看历史
# 用法：git log --oneline 会列出 版本号 + 说明，最新的在最上面
run_git(["log", "--oneline"])

# ============================================================
# 第 5 步：git diff —— 看具体改了什么（先改一行再演示）
# ============================================================
print("\n【第 5 步】git diff：看某次改动前后差在哪")
print("（含义：diff = 差异对比。+ 号=新增的行，- 号=删除的行）")

# 这行是：模拟"改了一个文件"——往复习记录里追加一行文字
# 用法：open(文件, "a") 是追加模式；a 是 append，不会覆盖原内容
with open("git_practice_log.txt", "a", encoding="utf-8") as f:
    f.write("今天复习了 Git 的 6 个命令\n")

# 这行是：再次执行 git status，看"未存档的改动"
# 用法：改动后 status 会显示 modified（已修改）
print("\n改完文件后再看 status（会发现 git_practice_log.txt 显示 modified）：")
run_git(["status"])

# 这行是：执行 git diff，显示具体改动内容
# 用法：git diff 会显示 哪个文件、加了哪些行（+ 开头）
run_git(["diff"])

# ============================================================
# 第 6 步：把这次改动也存档（养成习惯）
# ============================================================
print("\n【第 6 步】把最后这次改动也 add + commit 存档")
print("（含义：写代码的规律 = 改一点 → 存一次，养成习惯）")
# 这行是：把改动文件加入暂存区
# 用法：git add 指定文件名，也可以 git add .
run_git(["add", "git_practice_log.txt"])
# 这行是：存档这次改动
# 用法：commit -m 写清楚这次改了什么
run_git(["commit", "-m", "追加复习记录"])

# 这行是：最后再看一眼完整历史
# 用法：git log --oneline 确认新增了一条记录
print("\n最终存档历史：")
run_git(["log", "--oneline"])

# 这行是：收尾提示
# 用法：print 输出完成提示
print("\n✅ 复习完成！对照上面每一步，理解每个命令是干什么的")
