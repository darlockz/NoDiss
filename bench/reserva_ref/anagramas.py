def agrupar(p):
    g={}
    for w in p: g.setdefault("".join(sorted(w.lower())),[]).append(w)
    return list(g.values())
