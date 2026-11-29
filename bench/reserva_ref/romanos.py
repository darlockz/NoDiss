V=[(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
def a_romano(n):
    if not 1<=n<=3999: raise ValueError
    s=""
    for v,r in V:
        while n>=v: s+=r; n-=v
    return s
def de_romano(t):
    m={"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}; tot=0
    for i,c in enumerate(t):
        v=m[c]
        if i+1<len(t) and m[t[i+1]]>v: tot-=v
        else: tot+=v
    return tot
