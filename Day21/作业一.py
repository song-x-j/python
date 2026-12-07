import os
import numpy as np
from day21_captcha_gen import  generate_captcha
from day21_captcha_preprocess import preprocess
os.makedirs('D:\\pythonProject\\Day21\\batch',exist_ok=True)
for i in range(10):
    answer,img=generate_captcha()

    img.save(rf'batch\_{i}.png')
    _, block = preprocess(img)
    n =len(block)
    if n==4:
        print(f"第{i}张是4,答案是{answer},块数{n}")
    else:
        print(f"第{i}，不是4个，答案是{answer}快数{n}")

