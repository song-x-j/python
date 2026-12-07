# def make_order(name, qty=1, size="中杯", ice=False):
#     price=0
#     if size=='中杯':
#         price=6
#     elif size=='大杯':
#         price=9
#         total_price=qty*price
#         ice_text='少冰'if ice else '正常冰'
#         order=f'{name}{qty}{ice_text}{total_price}'
#         print(order)
#         pri
#         nt(total_price)
visit=0
def increase():
    global visit
    visit+=1
increase()
increase()
increase()
print(visit)
books = [("活着", "9.3"), ("三体", "9.0"), ("百年孤独", "9.2"), ("小王子", "8.7")]
a=sorted(books,key=lambda b:b[1],reverse=True)
print(a)
topbooks=list(filter(lambda b:float(b[1])>=9.0,books))
print(topbooks)
score=list(map(lambda b:float(b[1]),books))
print(f'平均分{sum(score)/len(books):.2f}')
