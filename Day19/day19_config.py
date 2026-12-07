# day19_config.py
# 主线案例3：配置文件管理——把请求头、Cookie 等配置集中存放
# 教材对应：《Python3网络爬虫开发实战》配置管理思路
# 用法：直接运行（不需要联网），会自动生成 config.json 并读取

import json  # json：读写配置文件

# ---------- 1. 为什么需要配置文件 ----------
# 爬虫代码里塞满 User-Agent、Cookie、代理地址会很乱：
#   · 代码又长又难读
#   · 换Cookie要改代码
#   · 多个人/多个项目没法共享
# 正确做法：配置单独放一个JSON文件，代码只负责"读配置"

# ---------- 2. 创建配置文件 config.json ----------
config_data = {                       # 配置字典
    "base_url": "https://book.douban.com/top250",  # 目标网址
    "headers": {                      # 请求头（浏览器指纹）
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html",        # 接受的内容类型
        "Accept-Language": "zh-CN,zh;q=0.9",  # 语言偏好
    },
    "cookie": 'bid=8olpIC01Mi0; ll="118220"; _vwo_uuid_v2=D27F60A23B44CBEA27F2E5F0BDC38C04D|9809d03678a70252bbc48abca2ab31f8; _pk_id.100001.3ac3=71c12060d4838033.1792046223.; viewed="1007305"; _ga=GA1.1.1405098879.1792570278; _ga_Y4GN1R87RG=GS2.1.s1792570278$o1$g1$t1792570401$j60$l0$h0; _pk_ref.100001.3ac3=%5B%22%22%2C%22%22%2C1792570424%2C%22https%3A%2F%2Fsec.douban.com%2F%22%5D; _pk_ses.100001.3ac3=1; __utma=30149280.938160848.1791440742.1792548975.1792570424.10; __utmc=30149280; __utmz=30149280.1792570424.10.4.utmcsr=sec.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utma=81379588.1074345892.1792046223.1792548975.1792570424.6; __utmc=81379588; __utmz=81379588.1792570424.6.3.utmcsr=sec.douban.com|utmccn=(referral)|utmcmd=referral|utmcct=/; ap_v=0,6.0; __utmb=30149280.2.10.1792570424; __utmb=81379588.2.10.1792570424',  # Cookie占位，真实使用时替换
    "timeout": 10,                    # 超时秒数
    "retry": 3,                       # 失败重试次数
}
with open("config.json", "w", encoding="utf-8") as f:  # 写配置
    json.dump(config_data, f, ensure_ascii=False, indent=2)  # 存成格式化的JSON
print("config.json 已生成，内容见文件")

# ---------- 3. 读取配置：封装一个函数 ----------
def load_config(path="config.json"):
    # 功能：读取JSON配置文件，返回配置字典
    # 参数path：配置文件路径，默认config.json
    # 返回值：配置字典
    with open(path, "r", encoding="utf-8") as f:  # 打开文件读
        return json.load(f)           # 返回还原的字典

config = load_config()                # 调用函数拿配置
print("读取到的 base_url：", config["base_url"])
print("读取到的 User-Agent：", config["headers"]["User-Agent"])

# ---------- 4. 实战用法：配置驱动请求 ----------
# 场景：以后写爬虫，请求参数全部从config取，改配置不改代码
def build_headers():
    # 功能：从配置文件组装请求头
    # 返回值：请求头字典
    cfg = load_config()               # 读配置
    return cfg["headers"]             # 返回headers部分

headers = build_headers()             # 拿组装好的请求头
print("组装好的请求头：", headers)
#拿到重试次数
def load_retry(r='config.json'):
    with open(r,'r',encoding='utf-8')as f:
        config=json.load(f)
    return config['retry']
print('重复次数',load_retry())
