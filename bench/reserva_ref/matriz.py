def transponer(m): return [list(r) for r in zip(*m)]
def multiplicar(a,b):
    if len(a[0])!=len(b): raise ValueError
    return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
