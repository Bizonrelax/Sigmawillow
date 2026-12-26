# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new):
    global src
    assert src.count(old) == 1, f"{src.count(old)} != 1: {old[:60]!r}"
    src = src.replace(old, new)

rep('    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и карточкам)",',
    '    "init — каркас; slice — срез (кэш дрейфа по INDEX и карточкам)",')
rep('    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF)",',
    '    "migrate — наследие; decompile — русский DSL; flow — граф, 7 проверок (GOTO/NEXT в IF)",')
rep('    "branch — ветки/возвраты (return из open/returned, returned); budget — оценка против потолка (<=18000)",',
    '    "branch — ветки/возвраты (return из open/returned); budget — оценка против потолка (<=18000)",')
rep('    "guard — права по путям/intent (роль+владелец, задача из замка, github-замки)",',
    '    "guard — права по путям/intent (роль+владелец, задача из замка, github)",')
rep('    "lever — приказы; publish/merge — гейт отчёта+фиксации+lint; токен в env, исключение git rm --cached",',
    '    "lever — приказы; publish/merge — гейт отчёта+фиксации+lint; токен в env, git rm --cached",')
rep('    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP; словарь %s",',
    '    "selftest — золотые A–G+V+P+Q, без сети; git<2.28 SKIP; словарь %s",')
rep('    "P2-31 — закрыт блоком 25 (vol). Доп: недетерминизм 15.11 исправлен (INTAKE-<n>.tsv).",',
    '    "P2-31 — закрыт блоком 25 (vol); недетерминизм 15.11 исправлен.",')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("passport trim3:", len(src.encode()))
