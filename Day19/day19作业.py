# # import os
# # big_file='demo_big.txt'
# # with open(big_file,'w',encoding='utf-8')as f:
# #     for i in range(100000):
# #         f.write(f'第{i}行\n')
# # size=os.path.getsize(big_file)
# # print(f'生成的大小{size/1024/1024:.1f}MB ')
# # with open(big_file,'r',encoding='utf-8')as f:
# #     all_text=f.read()
# # print(f"全量读取成功:{len(all_text)}个字符")
# # count=0
# # with open(big_file,'r',encoding='utf-8')as f:
# #     while True:
# #         chunk=f.read(4096)
# #         if not chunk:
# #             break
# #         count+=len(chunk)
# # print(f"分块读取统计:共{count}")
# # line_num=0
# # with open(big_file,'r',encoding='utf-8') as f:
# #     for line in f:
# #         line_num+=1
# #         if line_num<=3:
# #             print(line.strip())
# # print(f'共{line_num}')
# # keyword='第'
# # count_kw=0
# # with open(big_file,'r',encoding='utf-8')as f:
# #     for line in f:
# #         if keyword in line:
# #             count_kw+=1
# # print(f'关键词{keyword}出现次数{count_kw}'
# # )
# # os.remove(big_file)
# # print('文件已清理')
# # import json
# # books={
# #     'title':'活着',
# #     'author':'余华',
# #     'score':9.3,
# #     'tags':['文学',"小说"],
# # }
# # json_str=json.dumps(books,ensure_ascii=False)
# # back=json.loads(json_str)
# # print("还原之后",back)
# # print('还原之后的书名',back['title'])
# # with open('s.json','w',encoding='utf-8')as f:
# #     json.dump(books,f,ensure_ascii=False,indent=2)
# # with open('s.json','r',encoding='utf-8')as f:
# #     loaded=json.load(f)
# # print(loaded)
# # books_list=[]
# # for i in range(5):
# #     books_list.append({
# #         'title':f'{i}',
# #         'score':9.0+0.1*i,
# #     })
# # with open('s.json','w',encoding='utf-8')as f:
# #     json.dump(books_list,f,ensure_ascii=False,indent=2)
# # print("5本书已保存在s.json")
# import json
# config_data={
#     "base_url":"https://book.douban.com/top250",
#     "headers":{
#         "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
#         "Accept": "text/html",
#         "Accept-Language": "zh-CN,zh;q=0.9",
#     },
#     "cookie":
#     "bid=8olpIC01Mi0; ll='118220'; _vwo_uuid_v2=D27F60A23B44CBEA27F2E5F0BDC38C04D|9809d03678a70252bbc48abca2ab31f8; viewed='1007305'; __utma=30149280.938160848.1791440742.1792486604.1792548975.9; __utmz=30149280.1792548975.9.3.utmcsr=cn.bing.com|utmccn=(referral)|utmcmd=referral|utmcct=/; Hm_lvt_6d4a8cfea88fa457c3127e14fb5fabc2=1792570273; Hm_lpvt_6d4a8cfea88fa457c3127e14fb5fabc2=1792570273; HMACCOUNT=1465E97F5EAD59F9; _ga_Y4GN1R87RG=GS2.1.s1792570278$o1$g0$t1792570278$j60$l0$h0; _ga=GA1.1.1405098879.1792570278",
#     "timeout":10,
#     "retry":3,
# }
# with open('config.json','w',encoding='utf-8')as f:
#     json.dump(config_data,f,ensure_ascii=False,indent=3)
# print('config_json已生成')
# def load_config(path='config.json'):
#     with open(path,'r',encoding='utf-8')as f:
#         return json.load(f)
# config=load_config()
# print("读取之后的base_url",config['base_url'])
# print('读取到的Use-agent:',config['headers']['User-Agent'])
# def build_headers():
#     cfg=load_config()
#     return cfg['headers']
# headers=build_headers()
# print('组装好的请求头',headers)
# line_num = 0
# top_book = ""
# best_score = 0
# with open('D:\pythonProject\Day17\douban_top250.csv','r',encoding='utf-8')as f:
#     for line in f:
#         line=line.strip()
#         parts=line.split(',')
#         if not line or line.startswith('书名'):
#             continue
#         line_num+=1
#         score=float(line[2])
#         if score>best_score:
#             best_score=score
#             top_book=line[0]
# print(f'一共{line_num}本书')
import json

# 造一个"书的信息"字典（替代 parse_author_info 的结果）
book_info = {
    "title": "活着",
    "author": "余华",
    "publisher": "作家出版社",
    "year": 2012,
}
with open('book_info.json','w',encoding='utf-8')as f:
    json.dump(book_info,f,ensure_ascii=False,indent=2)
with open('book_info.json','r',encoding='utf-8')as f:
    loaded=json.load(f)
print('出版社',book_info['publisher'])
