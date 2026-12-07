# 🐍 Python 学习笔记

> 开始时间：2026年9月11日
> 目标：数据科学与大数据技术专业 · 从大一打好基础
> 学习方式：做中学（每学一个知识点，配一个可运行的小例子）

---

## 2026-09-11 · Day 1

### 知识点：random.randint —— 生成随机整数

#### 一句话理解

`answer = random.randint(1, 100)` 的意思：**从 1 到 100 之间随机挑一个整数，存进变量 `answer` 里**（两头都包含，可能是 1，也可能是 100）。

#### 拆开看

| 部分 | 含义 |
|------|------|
| `import random` | 导入 Python 的「随机数模块」，里面有很多跟随机有关的工具 |
| `random.randint(1, 100)` | 调用模块里的 `randint` 函数，在 1~100（含两端）之间随机生成一个整数 |
| `answer = ...` | 把右边的结果赋值给变量 `answer`，之后程序用这个变量记住答案 |

#### 示例代码

```python
import random

# 生成 1~100 的随机整数
answer = random.randint(1, 100)
print(answer)      # 每次运行结果都可能不同

# 常见用法
random.randint(0, 1)      # 抛硬币：0 或 1
random.randint(1, 1000)   # 更大范围的随机数
```

#### 易错提醒

1. `randint(1, 100)` 生成的是**整数**，不是小数；想生成小数用 `random.random()`（0~1 之间的小数）。
2. 范围**两头都包含**：`randint(1, 3)` 可能得到 1、2、3。
3. 必须先 `import random` 才能用，否则会报 `NameError`。

#### 今天的小成果

- ✅ 完成 Day 1 任务：猜数字游戏（`guess_number.py`）
- ✅ 用到的知识点：变量、数据类型、输入输出、random、while 循环、if/elif/else、try/except

---

## 2026-09-11 · Day 1（补充）

### 知识点：try / except —— 异常处理

#### 一句话理解

**程序出错时不崩溃，而是执行备用代码**。`except ValueError` 表示"如果出现 ValueError 这种错误，就执行下面的代码"。

#### 标准写法（重点）

```python
try:
    guess = int(input("请输入你的猜测: "))   # 用户输入 "abc" 会报错
except ValueError:                          # ✅ 正确：后面跟「错误类型」类名，不带括号
    print("输入无效，请输入一个整数！")       # 出错时执行这里
```

| 写法 | 对不对 | 原因 |
|------|--------|------|
| `except ValueError:` | ✅ | except 后面跟**异常类型**（类名） |
| `except ValueError():` | ❌ | 带括号是**调用/创建实例**，except 不需要 |

#### 常见异常类型

| 类型 | 什么时候触发 | 例子 |
|------|------------|------|
| `ValueError` | 类型转换失败 | `int("abc")` |
| `TypeError` | 类型不匹配 | `"1" + 2` |
| `FileNotFoundError` | 文件不存在 | `open("不存在.txt")` |

#### 今天的小成果（更新）

- ✅ 完成 Day 1 任务：猜数字游戏（`guess_number.py`），非法输入已被 try/except 拦截
- ✅ 学完两个知识点：random.randint、try/except 异常处理

---

## 2026-09-11 · Day 2

### 知识点：条件判断 + 循环（for / while）

#### 一句话理解

循环 = **让一段代码重复执行**；条件 = **按情况走不同分支**。两者组合能解决 90% 的重复劳动。

#### for 循环（适合"知道要循环几次"）

```python
for i in range(1, 101):   # range(1,101) 生成 1~100，注意：含头不含尾
    print(i)              # 打印 1 到 100
```

**`range()` 易错点**：`range(1, 101)` 包含 1，**不包含 101**。想打印 1~100 就要写到 101。

#### while 循环（适合"不知道几次，看条件"）

```python
n = 1
while n <= 100:   # 条件为真就一直循环
    n = n + 1     # 必须让条件"往假的方向变"，否则死循环！
```

**死循环警告**：while 里一定要有改变条件的语句，否则程序永远不结束（猜数字游戏里的 `while True` 靠 `break` 跳出）。

#### 嵌套循环（九九乘法表的核心）

```python
for i in range(1, 10):          # 外层：行
    for j in range(1, i + 1):   # 内层：列
        print(f"{j}x{i}={i*j}", end="  ")
    print()                     # 每行结束换行
```

#### break 和 continue（控制循环的两个开关）

| 关键词 | 作用 | 例子 |
|--------|------|------|
| `break` | 立刻**退出整个循环** | 找到质数就停 |
| `continue` | 跳过**本次**，继续下一次 | 跳过奇数只打印偶数 |

#### 练习成果

- ✅ `day2_loop.py`：累加求和（for/while 双版本）、九九乘法表、质数判断、偶数打印
- ✅ 验证：1+2+...+100 = 5050、97 是质数、九九乘法表正确

---

## 2026-09-11 · Day 2（补充）

### 知识点：`a += 1` 和 `a = a + 1` 的区别

#### 一句话理解

**效果完全一样，只是写法不同**：`a += 1` 是 `a = a + 1` 的简写（"自己加 1 再存回自己"）。

```python
a = 10
a = a + 1   # 11

b = 10
b += 1      # 11，等价简写
```

#### 常用复合赋值

| 简写 | 等于 | 意思 |
|------|------|------|
| `a += 1` | `a = a + 1` | 自己加 1 |
| `a -= 2` | `a = a - 2` | 自己减 2 |
| `a *= 3` | `a = a * 3` | 自己乘 3 |
| `a /= 2` | `a = a / 2` | 自己除以 2 |

#### 易错提醒

1. `n += 1` 和 `n = n + 1` 对**数字**完全等价，可以放心互换。
2. 对**列表**等可变对象，`+=` 是原地修改、`a = a + b` 是新建对象——学到列表再深究。
3. 写循环时建议用 `n += 1`（更简洁、更专业）。

---

## 2026-09-11 · Day 2（补充2）

### 知识点：range —— 生成一串数字

#### 核心规则（必记）

> **含头不含尾**：`range(起始, 结束)` 包含起始，**不包含结束**。

```python
range(1, 5)   # 1, 2, 3, 4（没有 5）
range(0, 3)   # 0, 1, 2
```

#### 三种写法

| 写法 | 意思 | 生成结果 |
|------|------|---------|
| `range(5)` | 从 0 开始，到 5 前 | 0, 1, 2, 3, 4 |
| `range(2, 6)` | 从 2 开始，到 6 前 | 2, 3, 4, 5 |
| `range(1, 10, 2)` | 从 1 开始，每次 +2 | 1, 3, 5, 7, 9 |

第三个参数是**步长**（每次跳几格）。

#### 三个易错点

1. **含头不含尾**：想要 1~100 要写 `range(1, 101)`，写 `range(1, 100)` 只有 1~99。
2. **倒序用负数步长**：`range(10, 0, -1)` → 10, 9, ..., 1。
3. **range 不是列表**：`print(range(1,5))` 显示 `range(1,5)`；要看数字需 `list(range(1,5))` → `[1,2,3,4]`。

#### 配套记忆

- `range` 常和 `for` 循环搭配：`for i in range(1, 11): print(i)`
- 想循环"多少次"就用 `range(次数)`：`for i in range(3)` 循环 3 次

---

## 2026-09-12 · Day 3

### 知识点：列表 list / 字典 dict / 元组 tuple

#### 一句话理解（三种容器）

| 容器 | 符号 | 能不能改 | 适合装什么 | 记忆 |
|------|------|---------|-----------|------|
| 列表 list | `[]` | ✅ 能增删改 | 一串同类型数据（成绩、名字） | "可变数组" |
| 字典 dict | `{}` | ✅ 能增删改 | "名字→值"对应关系 | "查字典" |
| 元组 tuple | `()` | ❌ 不能改 | 不变的数据（坐标、日期） | "只读列表" |

#### 列表常用操作（背熟）

```python
scores = [90, 85, 78]   # 创建
scores[0]               # 取第一个（索引从0开始！）
len(scores)             # 长度 = 3
scores.append(92)       # 末尾追加
scores.insert(1, 88)    # 插到索引1
scores[2] = 86          # 修改索引2
scores.pop(1)           # 删除索引1并返回它
scores.sort()           # 从小到大排序
```

#### 字典常用操作（背熟）

```python
d = {"name": "小明", "score": 90}  # 创建（键: 值）
d["name"]                          # 按键取值 → "小明"
d["score"] = 95                    # 修改值
d["city"] = "济南"                 # 新增键值对
del d["age"]                       # 删除键值对
for k in d.keys():                 # 遍历所有键
for v in d.values():               # 遍历所有值
for k, v in d.items():             # 同时遍历键和值
```

#### 实战：学生成绩管理系统雏形

- 结构：`students` 列表，每个元素是"学生字典" `{"name": ..., "score": ...}`
- 三步套路：**遍历展示 → 累加求平均 → 比较找最高分**
- 输出验证：平均分 84.33、最高分 小明(90)

#### 易错提醒

1. **索引从 0 开始**：`scores[0]` 是第一个，`scores[3]` 是第四个。
2. **元组不能改**：`t[0] = 100` 会报 TypeError。
3. 字典取值用 `d["键"]`，**键不存在会报 KeyError**（以后学 `.get()` 防报错）。

#### 小成果

- ✅ `day3_list_dict.py` 运行通过，四种容器操作 + 成绩系统雏形全部验证
- ✅ 每行代码带注释（含义+用法），符合学习要求

---

## 2026-09-12 · Day 3（巩固）

### 实战巩固：3 个真实场景小项目

文件：`day3_exercise.py`（全部运行通过）

| 练习 | 场景 | 用到的容器技巧 |
|------|------|---------------|
| 练习1 | 通讯录管理 | 列表套字典 + 遍历 + 按条件查找（if 判断） |
| 练习2 | 购物车结算 | 列表套字典 + 单价×数量小计 + 累加总价 |
| 练习3 | 成绩单统计 | 列表套**元组** + 元组解包 `for name, score in ...` + 求平均/最高 |

#### 关键复用套路（背下来，后面项目一直用）

```python
# 套路1：列表套字典 → 存多条"记录"
records = [{"name": "张三", "phone": "138..."}, ...]
for r in records:
    print(r["name"], r["phone"])

# 套路2：列表套元组 → 存"不可变记录"
rows = [("小明", 90), ("小红", 85)]
for name, score in rows:      # 元组直接解包
    print(name, score)

# 套路3：累加求总/平均
total = 0
for item in cart:
    total += item["price"] * item["qty"]
avg = total / len(cart)

# 套路4：找最大（先假设第一个最大，逐个比较）
top = records[0]
for r in records:
    if r["score"] > top["score"]:
        top = r
```

#### 小成果

- ✅ 3 个练习全部验证通过：通讯录查找、购物车总价 49.00、平均分 85.25/最高小明(90)

---

## 2026-09-13 · Day 4

### 知识点：函数 function —— 把代码打包，起名，随时调用

#### 一句话理解

函数 = **一段有名字的代码块**。定义一次，到处调用；把重复代码写一遍，之后喊名字就行。

#### 三个核心概念

```python
# 1. 定义函数（def = define）
def 函数名(参数):
    代码体

# 2. 带参数：函数能"收数据"
def add_student(student_list, name, score):
    student_list.append({"name": name, "score": score})

# 3. 带返回值：函数能"交结果"
def calc_average(student_list):
    return total / len(student_list)   # return 把结果还给调用处

avg = calc_average(students)   # 调用并接住返回值
```

#### 关键规则

| 规则 | 说明 |
|------|------|
| 先定义后调用 | 调用必须写在定义**之后** |
| 参数按顺序对应 | `add_student(list, "小明", 90)` → 参数1→list, 参数2→"小明" |
| `return` 就结束 | return 后面的代码不再执行 |
| 返回多个值 | `return a, b` 返回**元组**，调用处用 `a, b = 函数()` 解包 |
| `main()` 惯例 | 主流程放 main 函数里，最后一行 `main()` 启动 |

#### 函数的好处（为什么值得学）

1. **复用**：同一功能只写一次，多处调用（添加学生调了3次）
2. **好读**：函数名就是说明（`show_all`、`find_top` 一看就懂）
3. **好改**：改一个函数，所有用到的地方一起变

#### 实战成果

- ✅ `day4_function.py`：5 个函数（欢迎/添加/平均/最高/显示）+ main 主流程，全部跑通
- ✅ 输出验证：平均分 84.33、最高分 小明(90)，与 Day3 结果一致（重构不改功能）

---

## 2026-09-14 · Day 5

### 知识点：文件读写 + 异常处理

#### 一句话理解

文件读写 = **程序把数据存到硬盘（写）/ 从硬盘取回（读）**，关掉程序数据也不丢；异常处理 = **出错时不崩溃，给个友好提示**。

#### 写入文件（核心写法）

```python
# 用 with 打开文件，"w" = 写模式；with 用完全自动关闭
with open("students.txt", "w", encoding="utf-8") as f:
    f.write("小明,90\n")   # 写入一行；\n 是换行符，write 不会自动换行
```

**模式速记**：`"w"` 写入（覆盖旧内容）、`"r"` 读取、`"a"` 追加（不覆盖）。

#### 读取文件（两种方式）

```python
# 方式1：一次性全读
with open("students.txt", "r", encoding="utf-8") as f:
    content = f.read()        # 整个文件 -> 一个字符串

# 方式2：按行读（更常用）
with open("students.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()     # 每行 -> 列表的一个元素
```

#### 解析文本行（把文字变成数据）

```python
line = "小明,90\n"
line = line.strip()          # 去掉换行符和空格 -> "小明,90"
parts = line.split(",")      # 按逗号拆分 -> ["小明", "90"]
name = parts[0]              # "小明"
score = int(parts[1])        # ⚠️ 文件读出来全是字符串，必须 int() 转数字！
```

#### 异常处理（文件不存在不崩溃）

```python
try:
    with open("不存在.txt", "r", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError:     # 捕获"文件找不到"
    print("文件不存在，请检查文件名！")   # 友好提示而不是崩溃
```

#### 实战成果

- ✅ `day5_file.py`：写入→读取→解析→算平均分→异常处理→保存/加载函数，全部跑通
- ✅ 生成文件：`students.txt`、`saved_data.txt`（在 practice 目录）
- ✅ 验证：平均分 84.33；打开不存在的文件不崩溃，返回空列表

#### 易错提醒

1. **读出来全是字符串**：`int(parts[1])` 必须转数字，否则算不了平均分。
2. `"w"` 会**覆盖**旧文件：想追加用 `"a"`。
3. 文件路径是相对脚本运行目录的，换位置跑注意路径。

---

## 2026-09-16 · Day 6

### 知识点：字符串方法 + 列表推导式

#### 一句话理解

字符串方法 = **清洗文字数据的工具**（去空格、拆分、替换）；列表推导式 = **一行代码生成/处理列表**。两者是数据分析清洗脏数据的最常用武器。

#### 字符串四大方法（背熟）

```python
s = "  小明 , 90 分  "

s.strip()        # 去掉两端空格和换行 → "小明 , 90 分"
s.replace("分","")  # 替换内容 → 把"分"换成空（即删除）
s.split(",")     # 按逗号拆分 → [" 小明 ", " 90 分 "]
"、".join(["小明","小红"])  # 列表拼回字符串 → "小明、小红"
```

**链式调用**（重点技巧，一行连续处理）：
```python
int(parts[1].replace("分", "").strip())
#     先删"分"字 → 再去空格 → 再转整数
```

#### 列表推导式（Python 特色，一行顶4行）

```python
# 普通写法（4行）
cleaned = []
for s in scores_raw:
    cleaned.append(int(s.strip()))

# 推导式（1行）⭐
cleaned = [int(s.strip()) for s in scores_raw]

# 带条件（只保留满足条件的）
high = [int(s.strip()) for s in scores_raw if int(s.strip()) > 85]
```

**语法模板**：`[对每个元素做什么 for 变量 in 列表 if 条件]`

#### 实战：清洗脏数据成绩单

- 脏数据：名字带空格、成绩带"分"字、有空行
- 清洗链路：`strip()` 去空格 → 跳过空行 → `split(",")` 拆分 → `replace("分","")` 删字 → `int()` 转数字
- 产出：`[{"name":"小明","score":90}, ...]`，平均分 85.25 ✅

#### 易错提醒

1. `strip()/replace()/split()` **不改变原字符串**，必须赋值或直接用结果（字符串是不可变的）。
2. `split()` 拆出来的**全是字符串**，算数前要 `int()`。
3. 推导式里的 `if` 是过滤条件，不是 else。

#### 小成果

- ✅ `day6_string.py` 运行通过：4 个字符串方法、join、列表推导式、脏数据清洗全验证

---

---

## 2026-09-16 · Day 7

### 知识点：Git 入门（临时插入，已并入计划）

#### 一句话理解

Git = **代码存档系统**。每写完一版代码就"拍一张照"存档，改坏了随时退回任意一版。比喻：游戏的存档/读档。

#### 三个仓库区域（核心）

| 区域 | 比喻 | 作用 |
|------|------|------|
| 工作区 | 桌面 | 正在写的代码（普通文件夹里的文件） |
| 暂存区 | 购物车 | `git add` 把要存档的文件挑进去 |
| 版本库 | 保险柜 | `git commit` 正式存档，永不丢失 |

#### 4 个必背命令

```bash
git init          # 初始化仓库（只做一次）
git add .         # 所有文件放进暂存区（. = 全部）
git commit -m "说明"  # 正式存档
git status        # 查看状态
git log --oneline # 查看存档历史
git diff          # 查看具体改了什么
```

#### 环境与成果

- Git 2.55.0 已装好（C:\Program Files\Git）
- `D:\pythonProject\practice` 已 init，2 次提交：
  - `05b0416` Day1-Day6 学习代码
  - `3041535` 追加小新成绩

#### 学习节奏约定（重要，长期有效）

1. **以后每天任务 = 原本主线计划 + 临时插入内容，合并成一份**，宁慢勿漏。
2. **每天学习案例从 1 个变成 2 个**：案例①巩固当天新知识点；案例②综合运用（把前几天知识串起来）。
3. Git 融入日常：每天写完代码用 git add + commit 存档。

---

---

## 2026-09-23 · Day 7（主线正式课）

### 知识点：模块 import（random / math）

#### 一句话理解

`import` = **把 Python 自带的工具包拿进来用**。Python 有大量内置"工具箱"（模块），`import` 之后就能调用里面的函数，不用自己重写。

#### 常用函数速查

```python
import random
random.randint(1, 100)   # 1~100 随机整数（含两端）
random.choice(["小明","小红"])  # 从列表随机挑一个（抽签）
random.uniform(60, 100)  # 60~100 随机小数

import math
math.sqrt(81)   # 开平方 → 9.0
math.floor(3.7) # 向下取整 → 3
math.ceil(3.2)  # 向上取整 → 4
math.pi         # 圆周率
```

#### 案例①（新知识点）import 基础

随机整数 / 随机抽签 / 随机小数 / 平方根 / 取整 / 圆周率，全部验证通过。

#### 案例②（综合运用）随机成绩系统

把前几天的知识全部串起来：

1. **Day3** 列表 + 字典：`[{"name":..., "score":...}]`
2. **Day5** 文件读写：`with open(..., "w"/"r", encoding="utf-8")`
3. **Day6** 字符串清洗：`strip()` / `split(",")` / 列表推导式

流程：随机生成 5 人成绩 → 存文件 → 读回 → 统计平均/最高/最低。

运行结果：共 5 人，平均 69.8 分，最高 79，最低 62 ✅

#### 今日约定执行

- ✅ 每天 2 个案例（①新知识点 ②综合运用）
- ✅ 每行中文注释 + 含义 + 用法
- ✅ Git 存档：`git add .` + `git commit -m "Day7 module"`

---

---

## 2026-09-23 · Day 7（补充）· Git 复习脚本

### 知识点：用 Python 脚本自动演示 Git 流程

#### 一句话理解

Git 命令记不牢 → 写一个 Python 脚本 `day7_git_practice.py`，运行一次自动走完 Git 完整流程（status → add → commit → log → diff → 再存档），边看输出边理解。

#### 脚本里的 6 步（对应 6 个命令）

| 步骤 | 命令 | 干什么 |
|------|------|--------|
| 1 | `git status` | 看当前状态：哪些文件改了/没存档 |
| 2 | `git add .` | 全部文件放进暂存区（购物车） |
| 3 | `git commit -m "说明"` | 正式存档（保险柜） |
| 4 | `git log --oneline` | 看存档历史 |
| 5 | `git diff` | 看具体改了什么（+ 新增 / - 删除） |
| 6 | 再次 add + commit | 养成"改一点存一次"的习惯 |

#### 关键技术：subprocess 执行外部命令

```python
import subprocess

# subprocess.run([程序路径, 参数...]) → 在 Python 里执行外部命令
p = subprocess.run([GIT, "status"], capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print(p.stdout)   # 命令的正常输出
print(p.stderr)   # 命令的错误输出
```

- `capture_output=True`：把命令输出"抓"住，不让它直接刷到屏幕
- `text=True`：以文本模式读取输出
- `errors="replace"`：中文乱码时用替换符兜底
- `p.returncode`：退出码（0=成功，非0=出错）

#### 运行结果（新存档 2 次）

- `33332b3` 追加复习记录
- `5e4070e` Day7 Git复习脚本：自动演示git流程
- （前面还有 5823477 module / 3041535 追加小新 / 05b0416 Day1-6）

#### 易错提醒

1. print 字符串里要写中文引号（「」），写英文双引号 `"` 会被 Python 当成字符串结束 → SyntaxError。
2. git add 后 commit 前，status 显示 staged（已暂存）；没 add 直接 commit 会提示 nothing to commit。
3. 中文文件名/内容，subprocess 记得加 `encoding="utf-8"` 和 `errors="replace"`。

---

## 2026-09-27 · Day 8 · json 模块 + 学生成绩管理系统

### 知识点：json 模块（数据分析天天用）

#### 一句话理解

`json` = 把 Python 里的字典/列表**存成文件**，下次打开还在。比 Day5 手动拼文本方便 100 倍。

#### 两个核心函数

```python
import json

# 存：json.dump(数据, open(文件名, "w", encoding="utf-8"))
json.dump(student, f, indent=2, ensure_ascii=False)

# 读：json.load(open(文件名, "r", encoding="utf-8"))
student = json.load(f)
```

- `indent=2`：文件里缩进排版，人看着舒服
- `ensure_ascii=False`：中文正常显示，不要变成乱码
- 存的是字典/列表，读回来还是字典/列表，类型不变

#### 案例②：学生成绩管理系统（综合运用）

功能：添加学生 / 查看所有 / 查询 / 算平均分 / 退出。
数据存在 `score_system.json`，启动时自动读、退出时自动存。

串起来的知识点：
- Day1：input() 输入、try/except 防错
- Day2：while True 主循环、break/continue
- Day3：字典存学生、列表存所有学生
- Day4：函数 load_data() / save_data()
- Day5：with open 文件读写
- Day6：列表推导式取成绩 `[stu["score"] for stu in students]`
- Day7：import json 模块
- Day8：json.dump / json.load 数据持久化

#### 易错提醒

1. print 字符串里别用英文双引号嵌套，会 SyntaxError。
2. input() 拿到的永远是字符串，比数字前要 int()/float() 转换。
3. 文件不存在时用 try/except FileNotFoundError 兜底，别让程序崩。
4. Git 操作前先确认终端末尾在 `practice>` 目录下。

---

---

## 2026-09-27 · Day 8 · json 模块 + 学生成绩管理系统

### 知识点：json 模块（数据分析天天用）

#### 一句话理解

json = 把 Python 里的字典/列表存成文件，下次打开还在。比 Day5 手动拼文本方便 100 倍。

#### 两个核心函数
```python
import json

# 存：json.dump(数据, open(文件名, "w", encoding="utf-8"))
json.dump(student, f, indent=2, ensure_ascii=False)

# 读：json.load(open(文件名, "r", encoding="utf-8"))
student = json.load(f)
```

- indent=2：文件里缩进排版，人看着舒服
- ensure_ascii=False：中文正常显示，不要变成乱码
- 存的是字典/列表，读回来还是字典/列表，类型不变

#### 案例2：学生成绩管理系统（综合运用）

功能：添加学生 / 查看所有 / 查询 / 算平均分 / 退出。
数据存在 score_system.json，启动时自动读、退出时自动存。

串起来的知识点：
- Day1：input() 输入、try/except 防错
- Day2：while True 主循环、break/continue
- Day3：字典存学生、列表存所有学生
- Day4：函数 load_data() / save_data()
- Day5：with open 文件读写
- Day6：列表推导式取成绩
- Day7：import json 模块
- Day8：json.dump / json.load 数据持久化

---

---

## 2026-10-07 · Day 9 · 异常处理进阶

### try/except/else/finally 四件套

```python
try:
    num = int(input("输入整数："))
except ValueError:
    print("不是数字")
else:
    print("没出错才执行这里")
finally:
    print("不管出不出错都执行这里")
```

- try：可能出错的代码放这里
- except：出错了怎么办
- else：没出错才执行
- finally：收尾，永远执行（关文件、关连接）

### raise 主动抛错

```python
if score < 0 or score > 100:
    raise ValueError("成绩必须在0到100之间！")
```

- raise = 自己制造一个错误，让 except 接住
- except ValueError as e：as e 把错误信息存起来，print(e) 显示原因

### 易错提醒
1. except 要写具体错误类型（ValueError），别裸写 except:
2. raise 后面跟错误类型 + 错误说明
3. while True + try/except 组合 = 反复问直到用户输对

---

---

## 2026-10-07 · Day 10 · 推导式进阶

### 列表推导式三种写法

```python
# 1. 普通转换：每个元素都变一下
[score / 10 for score in scores]

# 2. 加 if 过滤：只保留符合条件的
[score for score in scores if score >= 60]

# 3. 加 if-else 分类：每个元素都标记
["及格" if s >= 60 else "补考" for s in scores]
```

### 字典推导式

```python
# 快速生成 {键: 值}
{stu["name"]: stu["score"] for stu in students}
```

### 数据分析场景
- 从一堆数据里筛出及格的一行代码搞定
- 只要名字不要成绩：[stu["name"] for stu in ...]
- 按名字查分：做成字典后 score_dict["小红"] 一秒查到

---

---

## 2026-10-07 · Day 11 · 函数参数进阶

### 三种参数

```python
# 1. 位置参数：按顺序传，必须传
def say_hello(name, greeting):
    ...
say_hello("小明", "你好")

# 2. 默认参数：给个默认值，不传就用默认
def say_hello(name, greeting="你好"):
    ...
say_hello("小明")           # greeting自动用"你好"
say_hello("小红", "早上好")  # 传了就覆盖

# 3. 关键字参数：写清楚参数名，顺序可以乱
say_hello(greeting="晚上好", name="小刚")
```

### 多返回值
```python
def calc_avg(scores):
    avg = sum(scores)/len(scores)
    return avg, count   # 一次返回两个值
a, c = calc_avg([85,90])  # 用两个变量接
```

### 为什么封装成函数
- 主程序变干净：只看 add_student() / show_all() / find_student()
- 改功能只改函数里面，不用到处找
- 同一个函数可以反复调用

---

---

## 2026-10-08 · Day 12 · 作用域 + 删除功能

### 局部变量 vs 全局变量

```python
app_name = "系统"        # 全局变量（函数外面定义）

def show():
    local_var = "内部"    # 局部变量（函数里面定义）
    print(app_name)       # 函数内可以读全局变量
```

- 局部变量：只有函数内部能用，函数外面看不到
- 全局变量：整个程序都能读
- 函数里要改全局变量，必须先写 `global 变量名`

### 删除列表元素
```python
# pop(位置) 删除指定位置的元素，返回被删的那个
students.pop(index)
```

### 查找+删除逻辑
1. 遍历找到目标的位置 index
2. pop(index) 删除
3. 保存文件

---

---

## 2026-10-08 · Day 13 · 爬虫入门

### 爬虫三步走
1. requests.get(网址) → 拿到网页源代码
2. BeautifulSoup解析 → 从代码里找到要的内容
3. 存成CSV/JSON → Excel能打开

### 核心代码
```python
import requests
from bs4 import BeautifulSoup

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")
items = soup.find_all("span", class_="text")
```

### 注意
- headers里要加User-Agent伪装浏览器，不然网站可能拒绝
- find_all(class_="xxx") 注意class后面有下划线
- CSV写中文用 utf-8-sig 编码，Excel打开不乱码
- 练习网站：http://quotes.toscrape.com/

---

<!-- 以后每学一个新知识点，就往下追加新的一节，日期 + 标题 -->
