import csv,sys
d={}
for r in csv.DictReader(open(sys.argv[1])): d.setdefault(r["departamento"],[]).append(float(r["salario"]))
for k,v in sorted(d.items(),key=lambda x:-sum(x[1])/len(x[1])): print(f"{k}: {sum(v)/len(v):.2f}")
