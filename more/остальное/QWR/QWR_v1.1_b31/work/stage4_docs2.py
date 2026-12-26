# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEL = os.path.join(ROOT, "QWR_v1.1")
Q = os.path.join(DEL, "qwr", "bot", "bin", "qwr.py")
# 1) role cards: deny HANDBOOK like GUIDE
for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]:
    p = os.path.join(DEL, "qwr", "bot", "roles", r + ".txt")
    t = open(p, encoding="utf-8").read()
    assert t.count("qwr/GUIDE.md") == 1, r
    assert "qwr/HANDBOOK.md" not in t, r
    t = t.replace("qwr/GUIDE.md", "qwr/GUIDE.md,qwr/HANDBOOK.md")
    open(p, "w", encoding="utf-8").write(t)
# 2) qwr.py constants
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)
# D0 list + legend
rep('"qwr/bot/bin/*", "MANIFEST.json", "README.md", "SELFTEST.md", "qwr/GUIDE.md"]',
    '"qwr/bot/bin/*", "MANIFEST.json", "README.md", "SELFTEST.md", "qwr/GUIDE.md", "qwr/HANDBOOK.md"]')
rep('MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md.",',
    'MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md.",')
# VOL_CONTRACT
rep('    "task — new/status/get (оценка>0, потолок<=hard_max); index/journal/birth/inbox — append-only (12 колонок, x3)",',
    '    "task — new/status/get/list (оценка>0, потолок<=hard_max); ledger show; index/journal/birth/inbox — append+read/list (12 колонок, x3)",')
rep('    "depend — основания; cascade — ref/prf по DEPEND (гейты истины/новизны)",',
    '    "depend — основания add/list/get; cascade — ref/prf по DEPEND (гейты истины/новизны)",')
rep('    "branch — ветки/возвраты (return из open/returned); budget — оценка против потолка (<=18000)",',
    '    "branch — ветки new/list/get/return/exhaust (return из open/returned); budget — оценка против потолка (<=18000)",')
rep('    "lint — фиксации (LaTeX/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor — структура/бюджеты/состав/flow",',
    '    "lint — «неполнота» (LaTeX/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor/selftest --quiet; INDEX.md/CEILING.md регенерируются",')
rep('    "selftest — золотые A–G+V+P+Q, без сети; git<2.28 SKIP; словарь %s",',
    '    "selftest — золотые A–G+V+P+Q+R (165), --quiet, без сети; git<2.28 SKIP; словарь %s",')
# VOL_DEFECTS
rep('    "P2-28/29/33 — SELFTEST.md; P2-30/32/34/35/36 — qwr.py и доки: открыты, этап 4.",',
    '    "P2-28…P2-36 — ЗАКРЫТЫ этапом 4 (b30): читатели, регенерация, «неполнота», quiet, переиспользование, HANDBOOK; группа R, негативные 4/4.",')
ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("docs2 OK:", len(src.encode()))
