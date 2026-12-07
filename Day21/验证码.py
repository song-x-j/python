# import numpy as np
# from  PIL import Image
# from day21_captcha_gen import generate_captcha
# def process(img):
#     gray=img.convert('L')#变灰度
#     ary=np.array(gray)#np.array 变数组
#     bindry=ary<128#二值化
#     clo_nums=bindry.sum(axis=0)
#     blocks=[]
#     in_block=False
#     for x in range(len(clo_nums)):
#         if clo_nums[x]>0:
#             if not in_block:
#                 start_x=x
#                 in_block=True
#         else:
#             if in_block:
#                 blocks.append((start_x,x-1))
#                 in_block = True
#     if in_block:
#         blocks.append((start_x,len(clo_nums)-1))
#     digits=[]
#     for start,end in blocks:
#         block=bindry[:,start:end+1]
#         rows=np.where(block.any(axis=1))[0]
#         if len(rows)==0:
#             continue
#         digit_arr=block[rows[0]:rows[-1]+1,:]
#         digits.append((digit_arr,start))
#     return digits,blocks
# if __name__=="__main__":
#     answer,img=generate_captcha()
#     print(f'验证码答案{answer}')
#     digits,blocks=preprocess(img)
#     print(f"找到{len(blocks)}个数字块，位置左分别是")
#     for (start,end) in blocks:
#         print(f'{start}-{end}')
#     for i, (digit_arr, start) in enumerate(digits):    # i=第几个数字
#         h, w = digit_arr.shape                    # 取这个数字的高度、宽度
#         white_img = np.full((h, w), 255, dtype=np.uint8)   # 造一张全白背景（255=白）
#         white_img[digit_arr] = 0                  # 把"黑(True)"的位置涂成0（纯黑）
#         Image.fromarray(white_img).save(f"digit_{i+1}.png")   # 转回图片保存
#         print(f"   ✅ 数字{i+1} 已保存为 digit_{i+1}.png（共{len(blocks)}个）")
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
# # from PIL import Image,ImageDraw,ImageFont
# # import random
# # height=60
# # weight=200
# # count_nums=4
# # path1=r"C:\Windows\Fonts\Arial.ttf"
# # path_size=30
# # def generate_img ():
# #     img=Image.new ('RGB',(weight,height),(255,255,255))#
# #     draw=ImageDraw.Draw (img)
# #     nums=''
# #     for _ in range (count_nums):
# #         nums+=str (random.randint (0,9))
# #     for _ in range (random.randint (0,5)):
# #         x1=random.randint (0,weight)
# #         y1=random.randint (0,height)
# #         x2=random.randint (0,weight)
# #         y2=random.randint (0,height)
# #         color = (random.randint (0, 25), random.randint (0, 25), random.randint (0, 25))
# #         draw.line ([(x1,y1),(x2,y2)],fill=color,width=2)
# #         font=ImageFont.truetype (path1,path_size)
# #         step=weight//count_nums
# #     for i,ch in enumerate (nums):
# #         x=i*step+random.randint (10,12)
# #         y=random.randint (2,6)
# #         draw.text ((x,y),ch,fill=(25,25,25),font=font)
# #     return nums,img######## 忘记返回值了！！！！！！！！！！！！！！！！！！！！！！
# # if __name__=='__main__':
# #     for round_num in range (3):
# #         nums, img= generate_img ()
# #         path=f'c_{round_num+1}.png'
# #         img.save (path)###3
from  PIL import Image,ImageDraw,ImageFont
import numpy as np
from day21_captcha_gen import generate_captcha,FONT_PATH,FONT_SIZE
from day21_captcha_preprocess import preprocess
TMPL_W,TMPL_H=20,30
def build_templates():
    font=ImageFont.truetype(FONT_PATH,FONT_SIZE)
    templates={}#填充
    for digit in "0123456789":
        img=Image.new("L",(30,40),255)
        draw=ImageDraw.Draw(img)
        draw.text((2,2),digit,fill=0,font=font)
        arr=np.array(img)<128
        rows=np.where(arr.any(axis=1))[0]
        clos=np.where(arr.any(axis=0))[0]
        if len(rows)==0:
            continue
        cropped=arr[rows[0]:rows[-1]+1,clos[0]:clos[-1]+1]
        templates[digit]=normalize(cropped)
    return templates
def normalize(digit_arr):
    pil_img=Image.fromarray((~digit_arr).astype(np.unit8)*255)
    pil_img=pil_img.resize((TMPL_W,TMPL_H))
    arr=np.array(pil_img)
    return arr<128
def match_digit(digit_arr,templates):
    d=normalize(digit_arr)
    best_digit,best_score="?",0.0
    for digit,tmpl in templates.items():
        overlap=(d&tmpl).sum()
        total=max(d.sum(),tmpl.sum(),1)
        score=overlap/total
        if score >best_score:
            best_score=score
            best_digit=digit
    return best_digit,best_score
def recognize(img,templates):
    digits,_=preprocess(img)
    result=''
    for digit_arr,_ in digits:
        ch,score=match_digit(digit_arr,templates)
        result+=charset_normalizer
    return  result
if __name__=='__main__':
    print('正在制作模板')
    templates=build_templates()
    print(f'{sorted(templates.keys())}')
    total=20
    correct=0
    for i in range(total):
        answer,img=generate_captcha()
        result=recognize(img,templates
                        )
        ok="ok"if result==answer else"错"
        if result==answer:
            correct+=1
        print(f'第{i+1:2d}张答案是{answer},识别为{result}{ok}')
        print(f'准确率:{correct}/{total}={correct/total*100:.0f}%')


















