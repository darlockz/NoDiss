import sys,re,collections
args=sys.argv[1:]; top=5
if "--top" in args: i=args.index("--top"); top=int(args[i+1]); del args[i:i+2]
w=re.findall(r"\w+",open(args[0]).read().lower())
for p,n in sorted(collections.Counter(w).items(),key=lambda x:(-x[1],x[0]))[:top]: print(p,n)
