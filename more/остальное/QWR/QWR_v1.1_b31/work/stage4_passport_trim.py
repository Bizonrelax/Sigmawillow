# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:70]!r}"
    src = src.replace(old, new)
rep('    "task — new/status/get/list (оценка>0, потолок<=hard_max); ledger show; index/journal/birth/inbox — append+read/list (12 колонок, x3)",',
    '    "task — new/status/get/list; ledger show; index/journal/birth/inbox — append+read/list (12 колонок)",')
rep('    "lint — «неполнота» (LaTeX/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor/selftest --quiet; INDEX.md/CEILING.md регенерируются",',
    '    "lint — «неполнота» (LaTeX/циклы/Самопроверка/INDEX.md); doctor/selftest --quiet; INDEX.md/CEILING.md регенерируются",')
rep('    "branch — ветки new/list/get/return/exhaust (return из open/returned); budget — оценка против потолка (<=18000)",',
    '    "branch — new/list/get/return/exhaust (return из open/returned); budget — против потолка (<=18000)",')
rep('    "selftest — золотые A–G+V+P+Q+R (165), --quiet, без сети; git<2.28 SKIP; словарь %s",',
    '    "selftest — A–G+V+P+Q+R (165), --quiet, без сети; git<2.28 SKIP; %s",')
rep('    "P2-28…P2-36 — ЗАКРЫТЫ этапом 4 (b30): читатели, регенерация, «неполнота», quiet, переиспользование, HANDBOOK; группа R, негативные 4/4.",',
    '    "P2-28…P2-36 — ЗАКРЫТЫ этапом 4 (b30): читатели/регенерация/«неполнота»/quiet/переиспользование/HANDBOOK; группа R, 4/4.",')
rep('C0=a2a/births/*,a2a/locks/*; D0=bot/{GATE.txt,roles/*,mod/*,dict/*,bin/*},MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md.",',
    'C0=a2a/births/*,a2a/locks/*; D0=bot/*,MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md.",')
ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("trim OK:", len(src.encode()))
