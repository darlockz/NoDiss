class Cuenta:
    def __init__(self,titular,saldo=0): self.titular=titular; self.saldo=saldo; self.historial=[]
    def depositar(self,c):
        if c<=0: raise ValueError
        self.saldo+=c; self.historial.append(("deposito",c))
    def retirar(self,c):
        if c<=0 or c>self.saldo: raise ValueError
        self.saldo-=c; self.historial.append(("retiro",c))
