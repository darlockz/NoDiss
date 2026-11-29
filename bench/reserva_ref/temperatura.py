def convertir(v,de,a):
    if de not in "CFK" or a not in "CFK" or len(de)!=1 or len(a)!=1: raise ValueError
    c={"C":v,"F":(v-32)*5/9,"K":v-273.15}[de]
    if c< -273.15: raise ValueError
    return {"C":c,"F":c*9/5+32,"K":c+273.15}[a]
