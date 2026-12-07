# # import pandas as pd
# # import sqlite3
# # def make_by_dict():
# #     data={"姓名":['s','b','c'],
# #           'c语言成绩':[90,80.,60],
# #           'python成绩':[60,80,50]}
# #     df=pd.DataFrame(data)
# #     print(df)
# #
# #     print('列名',list(df.columns))
# #     print('行名',list(df.index))
# #     return df
# # make_by_dict()
# # def make_by_list():
# #     data=[['a',60,90],
# #           ['b',50,70],
# #           ['c',70,50]]
# #     df=pd.DataFrame(data,columns=['姓名','c语言成绩','python成绩'])
# #     print(df)
# #     print(df.head(2))
# #     return df
# #
# # make_by_list()
# # def explore(df):
# #     print(df.head(2))
# #     print(df.describe())
# #     print(df.info())
# #     return df
# # def read_csv():
# #     df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
# #     print(df.shape())
# #     print(list(df.columns))
# #     print(df.head(3))
# #     print(df['类型'].dtype)
# #     return df
# # def read_sqlite3():
# #     conn=sqlite3.connect('3.db')
# #     cor=conn.cursor()
# #     cor.execute('CREATE TABLE IF NOT EXISTS xxx(name TEXT,score int)')
# #     cor.execute("INSERT INTO values('王',80)")
# #     cor.execute("INSERT INTO values('宋',70)")
# #     conn.commit()
# #     df=pd.read_sql("SELECT * FROM  demo_tb",conn)
# #     print(df
# #           )
# #     conn.close()
# # if __name__=='__main__':
# #     df1=make_by_dict()
# #     df2=make_by_list()
# #
# #
# #   explore(df1)
#
#
#
#
#
#
#
#
#
# import pandas as pd
# import numpy as np
# def make_list():
#     df = pd.DataFrame({
#         "书名":  ["红楼梦", "活着", "活着", None, "三体"],
#         "评分":  [9.7, 9.4, 9.4, 8.8, np.nan],
#         "人数":  ["470091人评价", "927313人评价", "927313人评价", "无", "0人评价"],
#     })
#     return df
# def missing_(df):
#     print(df.isnull())
#     print(df.isnull().sum())
# def use_dropna(df):
#     df=df.copy()
#     df2=df.dropna()
#     return df2
# def use_dedup(df):
#     df=df.copy()
#     df2=df.drop_duplicates()
#     print(df2)
#
#     return df2
# def clean_douban():
#     df = pd.read_csv("D:/pythonProject/douban_book_top250.csv")
#     print(df['人数'].head(3))
#     df['人数']=df['人数'].str.extract(r'(\d+)')
#     df['人数']=df['人数'].astype(float)
#     print(df['人数'].head(3))
#     df['评分']=df['评分'].astype(float)
#     print(df['评分'].astype)
#     print(df[['评分','人数']].isnull().sum())
#     before=len(df)
#     df=df.drop_duplicates()
#     return df
# if __name__=='__main__':
#     dirty=make_list()
#     missing_(dirty)
#     use_dropna(dirty)
#     use_dedup(dirty)
#     clean_douban()
# a=np.arange(32).reshape((8,4))
# print(a)
# pon=np.arange(-5,5,0.1)
# print(pon)
# import pandas as pd
# def see_sit():
#     df=pd.read_csv("D:\pythonProject\douban_book_top250.csv")
#     parts=df['作者'].str.split("/",expand=True)
#     print(parts.head(3))
#     print('总列数',parts.shape[1])
#     return df
# def extract_fields():
#     df['价格']=df['作者'].str.extract(r"([\d])")
#     df['出版年份']=df['作者'].str.extrcat(r"(\d{4}-d{1,2})")
#     df['作者名']=df['作者'].str.split("/").str[0]
# def to_number():
#     df['价格']=df['价格'].str.replace('元','')
#     df['价格']=df['价格'].astype(flozat)
#     print(df['价格'].head(3),'类型',notna().sum(),'/',len(df))
#     print('最高价',df['价格'].max())
#     return df
# def to_date(df):
#     df['出版日期']=pd.to_datetime(df['出版年份'],format='%Y-%m',errors='coerce')
#     print(df['出版日期'].head(3))
#     return df
# def more_convert(df):
#     df["作者名"]=df['作者名'].str.replace(r"[]")
import pandas as pd
import sqlite3
# def make_by_dict():
#     deta={'姓名':["1",'2','3'],
#           '成绩':[80,5,60],
#           '年龄':[4,5,6]}
#     df=pd.DataFrame(deta)
#     print('列名',liet(df.columns))
#     print('恒明',list(df.index))
# def make_by_list():
#     rows=[
#         ['在','接受','啥不'],
#         [90,80,60],
#         [6,7,9]
#     ]
#     r=pd.DataFrame(rows,columns=['名字','分数','年龄'])
#     print(r)
#     return r
# def explore(df):
#     print(df.head(2))
#     print(df.info())
#     print(df.describe())
# def read_csv():
#     df=pd.read_csv("D:\pythonProject\douban_book_top250.csv")
#     print(df.shape)
#     print(list(df.columns))
#     print(df.head(3))
#     return df
# def read_sqlite3():
#     conn=sqlite3.connect("D:/pythonProject/999.db")
#     conn.execute("CREATE table IF NOT EXISTS sss(name Text ,score int )")
#     conn.execute("INSERT INTO sss values('车',80)")
#     conn.execute("INSERT INTO sss values('sb',100)")
#     conn.commit()
#     df=pd.read_csv("SELECT * FROM sss ",conn)
#     print(df)
#     conn.close()
#     return df
# if __name__=='__main__':
#
import pandas as pd
import sqlite3
import numpy as ny
def make_dirty():
    df=pd.DataFrame({"书名":["红楼梦",'活着',None,'活着','三体'],
                     '评分':[9.0,7.0,9.4,9.4,np.nan]})

    return df
def find_missing(df):
    print(df.isnull())
    print(df.isnull.sum())
def d(df):
    df=df.droppa()
    df=df.copy()
    print(df2)
    print(len(df2))
    return df2
def use_fillna(df):
    df['人数']=df['人数'].replace('无',np.nan)















