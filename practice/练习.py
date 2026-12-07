# import json
# students= {'name':'小明','score':10,'age':18,'hobbies':['篮球','代码']}
#
#
# with open('students.json','w',encoding='utf-8')as f:
#     json.dump(students,f,indent=2,ensure_ascii=False)
# with open('students.json','r',encoding='utf-8')as f:
#     loaded= json.load(f)
# print('1.读取回来的学生信息:')
# print(loaded)
# print('姓名:',loaded['name'],'成绩是:',loaded['score'])
# print('-'*50)
# Data_File='score_system.json'
# def lada_data():
#     try:
#         with    open(Data_File,'r',encoding='utf-8')as f:
#             return json.load(f)
#     except FileNotFoundError:
#         return []
# def save_data(stu_list):
#     with open(Data_File,'w',encoding='utf-8')as f:
#         json.dump(stu_list,f,indent=2,ensure_ascii=False)
# students=lada_data()
# print('='*40)
# print('学生信息管理系统')
# print('='*40)
# while   True:
#     print('1.添加学生')
#     print('2.查看所有学生')
#     print('3.查询某个学生')
#     print('4.算平均分')
#     print('5.退出')
#     choice=input('请输入选项:')
#     if  choice=="1":
#         name=input("请输入姓名")
#         try:
#             score=float(input('请输入成绩'))
#         except  ValueError:
#             print("成绩必须是数字")
#             continue
#         students.append({'name':name,'score':score})
#         save_data(students)
#         print(f'已添加:{name}:{score}')
#     elif choice == "2":
#         if len(students) == 0:
#             print("还没有任何学生记录。")
#         else:
#             print("\n所有信息")
#             for i,stu in enumerate(students,1):
#                 print(f"{i}.{stu['name']}-{stu['score']}分")
#     elif choice == "3":
#         keyword=input("输入要查的姓名:")
#         found=False
#         for stu in students:
#             if keyword in stu['name']:
#                 print(f"找到:{stu['name']}-{stu['score']}分")
#                 found=True
#         if not found:
#             print('没找到这个人')
#     elif choice == "4":
#         if len(students)==0:
#             print('还没学生,没法算平均分')
#         else:
#             scores=[stu['score'] for stu in students]
#             avg=sum(scores)/len(scores)
#             print(f"共{len(scores)}人,平均分{avg:.2f}")
#             print(f"最高{max(scores)}分,最低{min(scores)}分")
#     elif choice == "5":
#         save_data(students)
#         print('数据已保存,再见!')
#         break
#     else:
#         print("没有这个选项,请输入1-5")

# import json
# student={'name':'小明','score':60,'age':20,'hobbies':['打篮球','代码']}
# with open('students.json','w',encoding='utf-8')as f:
#     json.dump(student,f,indent=2,ensure_ascii=False)
# with open('students.json','r',encoding='utf-8')as f:
#     loaded=json.load(f)
# print("学生案例")
# print(loaded)
# print("姓名是:",loaded['name'],'得分是',loaded['score'])
# print("-"*50)
# Data_File="score_system.json"
# def load_data():
#     try:
#         with open(Data_File,'r',encoding='utf-8')as f:
#             json.dump(student,f,indent=2,ensure_ascii=False)
#     except FileNotFoundError:
#         return []
# def save_data(student_list):
#     with open(Data_File,'r',encoding='utf-8')as f:
#         json.dump(student_list,f,indent=2,ensure_ascii=False)
# students=load_data()
# print("学生信息查询系统")
# while   True:
#     print('\n菜单')
#     print('1.添加学生')
#     print('2.查看所有学生')
#     print('3.查询某个学生')
#     print('4.求平均分')
#     print('5.推出系统，谢谢使用')
#
#     choice=input("输入1-5的数字")
#     if choice=='1':
#         name=input("输入姓名")
#         try:
#             score=float(input("输入成绩"))
#         except  ValueError:
#             print("必须输入数字，重新输入")
#             continue
#         students.append({'name':name,'score':score})
#         save_data(students)
#         print(f"已添加学生{name},{成绩}")
#     elif choice=='2':
#         if len(students)==0:
#             print('还未存入学生')
#         else:
#             print("\n所有学生")
#             for i,stu in enumerate(students,1):
#                 print(f"{i}.{stu['name'],stu['score']}分")
#     elif choice=='3':
#         keyword=input("查询的学生姓名:")
#         found=False
#         for stu in students:
#             if keyword in stu['name']:
#                 print(f"找到:{stu['name'],stu['score']}分")
#                 found=True
#             else:
#                 print("不存在该学生")
#     elif    choice=='4':
#         if len(students)==0:
#             print("没有人,没法算")
#         else:
#             scores=[stu['score'] for stu in students]
#             ave=sum(scores)/len(students)
#             print("平均分是",ave,'最高分是',max(scores),"最低分是",min(scores))
#     elif choice=='5':
#         save_data(students)
#         print("谢谢你的使用,再见")
#         break
#     else:
#         print("请输入1-5的数字")
#
# def ask_number():
#     try:
#         num=int(input("输入一个数字:"))
#     except  ValueError:
#         print("请输入相应的数字，格式错误")
#         return None
#     else:
#         print(f"你输入的数字是{sum}看起来没问题")
#
#     finally:
#         print("不管成不成功都打印")
#         return sum
# result=ask_number()
# print("函数返回值是,",result)
# def get_score(prompt):
#     while True:
#         try:
#             score=float(input(prompt))
#             if score<0 or score>100:
#                 raise ValueError("成绩必须是0-100之间")
#             return score
#         except  ValueError as e:
#             print("输入不合法,",e)
#             print("请重新输入")
# math=get_score("输入数学成绩0-100")
# chinese=get_score("输入语文成绩0-100")
# total=math+chinese
# avg=total/2
# print(f'语文{chinese}，数学{math}')
# print(f'平均分{avg},总分{total}')
# import json
# students=[{'name':'小明','score':70},
#     {'name':'小白','score':60},
#           {'name':'小亮','score':50},
#           {'name':'小绿','score':80},
#           {'name':'小玲','score':100}
#           ]
# passed_students=[stu for stu in students if stu['score']>60]
# failed_student=[stu for stu in students if stu ['score']<60]
# print("案例1： 及格的学生")
# for stu in passed_students:
#     print(f"及格的学生",stu['name'],stu['score'])
# for stu in failed_student:
#     print(f"不及格的学生,",stu['name'],stu['score'])
# print(f"\n及格的人：{len(passed_students)}人")
# print(f'\n不及格的人:{len(failed_student)}人')
# passed_name=[stu for stu in passed_students]
# print("及格学生名单",passed_name)
# score_dict={stu['name']:stu['score'] for stu in students}
# print("按字典查分",score_dict)
# print("小明的成绩是",score_dict['小明'])
# import json
# scores=[10,123,40,50,60,70]
# tenths=[ score /10 for score in scores]
# print("案例成绩转10分制",tenths)
# passed=[score for score in scores if score>60]
# print('不及格的人')
# no=['及格' if score>=60 else '补考' for score in scores]
# square_dict={n:n*n for n in range(1,6)}
#
#
# students=[{'name':"小明",'score':40},
#           {'name':'小绿','score':50},
#            {'name':'小红','score':70},
#           {'name':'小白','score':90}]
# passed_students=[stu for stu in students if stu['score']>=60]
# no_students=[stu for stu in students if stu['score'] <60]
# ave=[]
# def say_hello(name,greeting='你好'):
#     print(f'{greeting},{name}')
# say_hello('小明')
# say_hello('小红','我测你的吗')
# say_hello(greeting='晚上好',name='小刚')
# def calc_avg(scores,pass_line=60):
#     avg=sum(scores)/len(scores)
#     pass_count=len([score for score in scores if score>pass_line])
#     return avg,pass_count
# s1=[60,50,80]
# avg1,p1=calc_avg(s1)
# print(f'成绩{s1}平均分 {avg1:.2f},合格人数{p1}')
# avg2,p2=calc_avg(s1,pass_line=70)
#
# students=[]
# def add_student(name,score):
#     students.append({'name':name,'score':score})
#     print(f'已添加{name}{score}')
#
# def show_all():
#     if len(students)==0:
#         print("没添加任何学生")
#     else:
#         print('已添加,所有学生')
#         for i,stu in enumerate(students,1):
#             print(f"{i}.{stu['name']},{stu['score']}")
# def find_student(keyword):
#     found=[stu for stu in students if keyword in stu]
#     if found:
#         print(f"已找到{stu['name']},{stu['score']}")
#     else:
#         print('没炸到')
# def show_student():
#     if len(students)==0:
#         print("没有添加")
#         return
#     scores=[stu['score'] for stu in students]
#     avg=sum(scores)/len(scores)
#     print(f"一共{len(scores)}人,平均分{avg},最高分{max(scores)},最低分{min(scores)}")
# add_student('小明',100)
# add_student('小红',199)
# add_student('校长',888)
# print()
# show_all()
# print(
# )
# find_student('明')
#
# print()
# show_all()
# app_name='学生信息管理系统'
# def show_app_name():
#     print("函数内读到的应用名字",app_name)
#     local_var='函数内的自变量'
#     print('函数内的局部变量',local_var)
# print('作用域')
#
# show_app_name()
# print('函数外也能读到,',app_name)
# score_count=0
# def add_count():
#     global score_count
#     score_count+=1
# add_count()
# add_count()
# print(f'添加了{score_count}个学生的内部变量被修改了')
# print('-'*50)
# import json
# Data_File='day12.students.json'
# students=[]
# def load_data():
#     global students
#     try:
#         with open(Data_File,'r',encoding='utf-8')as f:
#             students=json.load(f)
#     except FileNotFoundError:
#         students=[]
# def save_data():
#     with open(Data_File,'w',encoding='utf-8')as f:
#         json.dump(students,f,indent=2,ensure_ascii=False)
#
#
#
# def add_student(name,score):
#     students.append({'name':name,'score':score})
#     save_data()
#     print(f"已添加{name}{score}分")
# def delete_student(name):
#     global students
#     found_index=-1
#     for i,stu in enumerate(students):
#         if stu['name']==name:
#             found_index=i
#             break
#     if found_index==-1:
#         print("没找到叫这个的学生")
#     else:
#         removed=students.pop(found_index)
#         save_data()
#         print(f"已删除学生{removed['name']},分数{removed['score']}")
# def show_all():
#     if len(students)==0:
#         print("没有学生")
#     else:
#         for i,stu in enumerate(students,1):
#             print(f"{stu['name']},{stu['score']}分")
# load_data()
# add_student('小明',100)
# add_student("小红",1009)
# add_student("xi奥良",19)
#
# print("\n删除前")
# show_all()
# print("\n删除小红后")
# delete_student('小红')
# print("\n删除后")
# show_all()
# print("--尝试删除不存在的人---")
# delete_student('不存在')
# import my
# from my import avg,print_line,i_pass
# scores=[58,4,50,60,80]
# ave=my.avg(scores)
# print(f'全班成绩{scores}')
# print(f"平均分{ave:.1f}")
# print_line("-"*50)
# for score in scores:
#     status='及格' if my.i_pass(score) else'不及格'
#     comment=my.chengjipingjia(score)
# class1=[111,1,123,3,3,4,5]
# class2=[23,54,6,6888,89]
# avga=my.avg(class1)
# avgb=my.avg(class2)
# if avgb>avga:
#     print('2班更优秀')
# else:
#     print('1班更优秀')
#
#

for i in range(1,10):
    for p in range(1,i+1):
        print(f'{i}*{p}={i*p}',end=' ')
    print()











