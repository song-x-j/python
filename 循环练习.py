#输出100以内的素数

for num in range(0,100):
    is_prime=True
    for i in range(2,int(num/2)+1):
        if num%i==0:
            is_prime=False
            break
    if is_prime:
        print(num)
#佩波纳契数列
a,b=0,1
for _ in range(20):
    a,b=b,a+b
    print(a)
#水仙花数
for num  in range(0,1000):
    low=num%10
    mid=num//10
    high=num//100
    result=low**3+mid**3+high**3
    print(result)
#百钱百金问题
for x in range(0,21):
    for y in range(0,34):
        z=100-x-y
        if z%3==0 and x*5+y*3+z//3==100:
            print(f"公鸡{x},母鸡{y},小鸡{z}")
import random
money=1000
while money>0:
    print(f"你的总资产为{money}")
    while True:
        debt=int(input("请下注"))
        if 0<debt<money:
            break
        first_number=random.randint(1,7)+random.randint(1,7)
        if first_number==7 or 11 :
            print("你赢了")
            money+=debt
        elif first_number==12:
            print("庄家赢")
            money-=debt
        else:
            while True:
                second=random.randint(1,7)+random.randint(1,7)
                if second==first_number:
                    print("你赢了")
                    break
                elif second==6:
                    print("庄家赢")
                    break
print("你破产了")
"""扔一个筛子1000次,计算每一个点数出现的次数"""
