import re
def es_valido(n):
    m=re.fullmatch(r"(\d{8})-?([A-Za-z])",n or "")
    return bool(m) and "TRWAGMYFPDXBNJZSQVHLCKE"[int(m.group(1))%23]==m.group(2).upper()
