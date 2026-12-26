# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:70]!r}"
    src = src.replace(old, new)
rep('    "tokens — оценка байт→токенов, не счётчик платформы",',
    '    "tokens — оценка байт→токенов, не счётчик",')
rep('    "init — каркас; slice — срез (кэш дрейфа по INDEX и карточкам)",',
    '    "init — каркас; slice — срез (кэш дрейфа)",')
rep('    "migrate — наследие; decompile — русский DSL; flow — граф, 7 проверок (GOTO/NEXT в IF)",',
    '    "migrate — наследие; decompile — русский DSL; flow — граф (7 проверок)",')
rep('    "depend — основания add/list/get; cascade — ref/prf по DEPEND (гейты истины/новизны)",',
    '    "depend — add/list/get; cascade — ref/prf по DEPEND (гейты осей)",')
rep('    "cost — расход record/stats; claim/release — захват/освобождение (лимит по замкам, след по задаче, аренда)",',
    '    "cost — record/stats; claim/release — захват/освобождение (лимит, след, аренда)",')
rep('    "park — заморозка (ready без замороженных); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact+source)",',
    '    "park — заморозка; report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ, причина<=10, exact+source)",')
rep('"Потолки безопасности и экономические дефолты (мягкий предметный бюджет — в a2a/ceiling.tsv):"',
    '"Потолки безопасности и экономические дефолты (мягкий бюджет — a2a/ceiling.tsv):"')
ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("trim2 OK:", len(src.encode()))
