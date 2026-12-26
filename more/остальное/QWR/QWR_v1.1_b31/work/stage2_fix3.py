# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# гейт: самопроверка только если карточка существует (сироту ловит lint)
rep('''        if c[1] in ("prf", "emp") and dp and os.path.isfile(dp):
            cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
            ctxt = read(cp) if cp and os.path.isfile(cp) else ""
            if not re.search(r"самопроверка", ctxt, re.I):
                print(f"ОТКАЗ: precheck-фиксация — карточка {i} без раздела Самопроверка"); return 1''',
'''        if c[1] in ("prf", "emp") and dp and os.path.isfile(dp):
            cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
            if cp and os.path.isfile(cp) and not re.search(r"самопроверка", read(cp), re.I):
                print(f"ОТКАЗ: precheck-фиксация — карточка {i} без раздела Самопроверка"); return 1''')

# B9: удалить A9018 полностью (карточка + data + строка INDEX)
rep('''    ck("8.9 рецепт спуска без полноты: lint отказывает", rc == 1 and "полнота" in out, out)
    os.remove(os.path.join(dst, "fixrealm", "cards", "A9018.md"))''',
'''    ck("8.9 рецепт спуска без полноты: lint отказывает", rc == 1 and "полнота" in out, out)
    os.remove(os.path.join(dst, "fixrealm", "cards", "A9018.md"))
    os.remove(os.path.join(dst, "fixrealm", "data", "A9018.tsv"))
    _ip = os.path.join(dst, "fixrealm", "INDEX.tsv")
    _lines = [l for l in open(_ip, encoding="utf-8").read().splitlines() if not l.startswith("A9018\\t")]
    open(_ip, "w", encoding="utf-8").write("\\n".join(_lines) + "\\n")''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("fix3 OK:", len(src.encode()))
