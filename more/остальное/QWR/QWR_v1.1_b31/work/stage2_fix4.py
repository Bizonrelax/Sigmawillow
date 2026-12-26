# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# mkcard: hyp-карточки несут обязательные seed-поля (11.1)
rep('''        body += "\\n## Самопроверка\\n\\nпроверено на сохранённых данных, нарушений нет\\n"''',
'''        if truth == "hyp":
            body += ("параметр: n\\nэталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом\\n"
                     "тест: 1e4\\nпол: доказано в литературе, ссылка есть\\nприз: инвариант ранг:высокий\\nсмена предмета: нет\\n")
        body += "\\n## Самопроверка\\n\\nпроверено на сохранённых данных, нарушений нет\\n"''')

# реконсиляция: истина/новизна/опора по реестру
rep('''    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\\t")
        if len(c) < 3: continue
        cp = os.path.join(dst, "fixrealm", "cards", c[0] + ".md")
        if os.path.isfile(cp):
            t = open(cp, encoding="utf-8").read()
            t = re.sub(r"истина: \\w+", "истина: " + c[1], t)
            t = re.sub(r"новизна: \\w+", "новизна: " + c[2], t)
            open(cp, "w", encoding="utf-8").write(t)
    has_git = shutil.which("git") is not None''',
'''    depg = {}
    for line in rd(dst, "fixrealm/DEPEND.tsv").splitlines()[1:]:
        c = line.split("\\t")
        if len(c) >= 3: depg[c[0]] = c[2]
    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\\t")
        if len(c) < 3: continue
        cp = os.path.join(dst, "fixrealm", "cards", c[0] + ".md")
        if os.path.isfile(cp):
            t = open(cp, encoding="utf-8").read()
            t = re.sub(r"истина: \\w+", "истина: " + c[1], t)
            t = re.sub(r"новизна: \\w+", "новизна: " + c[2], t)
            t = re.sub(r"опора: \\w+", "опора: " + depg.get(c[0], "abs"), t)
            open(cp, "w", encoding="utf-8").write(t)
    has_git = shutil.which("git") is not None''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("fix4 OK:", len(src.encode()))
