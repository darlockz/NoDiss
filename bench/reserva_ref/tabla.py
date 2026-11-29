import csv,html,os
d=os.path.dirname(os.path.abspath(__file__))
rows=list(csv.reader(open(os.path.join(d,"datos.csv"))))
out=["<table>","<tr>"+"".join(f"<th>{html.escape(c)}</th>" for c in rows[0])+"</tr>"]
out+=["<tr>"+"".join(f"<td>{html.escape(c)}</td>" for c in r)+"</tr>" for r in rows[1:]]
open(os.path.join(d,"tabla.html"),"w").write("\n".join(out+["</table>"]))
