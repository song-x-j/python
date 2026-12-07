def avg(scores):
    avg=sum(scores)/len(scores)
    return avg
def i_pass(score,pass_line=60):
    if score>=pass_line:
        print("你已及格")
        return score>pass_line
    else:
        print('臭乐子，不及格')
        return score<pass_line
def print_line(fen='-',length=40):
    print(fen*length)
def chengjipingjia(score):
    if score>=90:
        print('非常优秀')
    elif score>=80:
        print('良好')
    elif score>=70:
        print('可以')
    else:
        print('乐乐')
score=chengjipingjia(60)