import json,os
p=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"productos.json")))
for x in sorted((x for x in p if x["stock"]<5),key=lambda x:x["nombre"]): print(x["nombre"],x["stock"])
