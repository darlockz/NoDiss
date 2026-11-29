from datetime import date
def dias_entre(a,b): return abs((date.fromisoformat(a)-date.fromisoformat(b)).days)
