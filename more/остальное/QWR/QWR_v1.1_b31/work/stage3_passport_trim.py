# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new):
    global src
    assert src.count(old) == 1, f"{src.count(old)} != 1: {old[:60]!r}"
    src = src.replace(old, new)

rep('    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и телам карточек: P1-12 закрыт)",',
    '    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и телам карточек)",')
rep('    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF распознаны: P1-17 закрыт)",',
    '    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF видны)",')
rep('    "depend — основания; cascade — ref/prf по DEPEND с гейтами истины/новизны (P0-8/9/10 закрыты)",',
    '    "depend — основания; cascade — ref/prf по DEPEND с гейтами истины/новизны",')
rep('    "branch — ветки/возвраты (return из open/returned, статус returned: P1-21 закрыт); budget — оценка против потолка (<=вход 18000: P1-20 закрыт)",',
    '    "branch — ветки/возвраты (return из open/returned, статус returned); budget — оценка против потолка (<=18000)",')
rep('    "cost — расход record/stats; claim/release — захват/освобождение (лимит по всем замкам, след по своей задаче, аренда продлевается: P0-7/P1-22 закрыты)",',
    '    "cost — расход record/stats; claim/release — захват/освобождение (лимит по всем замкам, след по задаче, аренда продлевается)",')
rep('    "guard — права по путям/intent (роль+владелец обязательны, задача из замка, удалённые замки в github: P0-4/5/6/P1-23 закрыты)",',
    '    "guard — права по путям/intent (роль+владелец обязательны, задача из замка, удалённые замки в github)",')
rep('    "task — new/status/get (оценка>0, потолок<=hard_max: P1-18 закрыт); index/journal/birth/inbox — append-only (12 колонок, точная строка, повтор x3: P0-10/P1-15 закрыты)",',
    '    "task — new/status/get (оценка>0, потолок<=hard_max); index/journal/birth/inbox — append-only (12 колонок, точная строка, x3)",')
rep('    "park — заморозка (ready исключает замороженные ветки: P1-13 закрыт); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact с источником: P1-19 закрыт)",',
    '    "park — заморозка (ready без замороженных); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact с источником)",')
rep('    "lever — приказы; publish/merge — пуш через гейт отчёта+фиксации+lint (P0-1/2/3 закрыты); токен в env не argv, исключение анализа git rm --cached (P1-24/25 закрыты)",',
    '    "lever — приказы; publish/merge — пуш через гейт отчёта+фиксации+lint; токен в env не argv, исключение git rm --cached",')
rep('    "prior/card-get — прошлые карточки; precheck — на данных, AST-белый список вместо eval (P0-11 закрыт)",',
    '    "prior/card-get — прошлые карточки; precheck — на данных, AST-белый список вместо eval",')
rep('    "lint — фиксации (LaTeX/заголовки/формулы/циклы DEPEND/короткий INDEX/Самопроверка/протухший INDEX.md: P1-14/16 закрыты); doctor — структура/бюджеты/состав/flow/манифест",',
    '    "lint — фиксации (LaTeX/заголовки/формулы/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor — структура/бюджеты/состав/flow/манифест",')
rep('    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP c причиной (P1-26 закрыт); словарь только %s (P1-27 закрыт)",',
    '    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP; словарь только %s",')
rep('    "P1-12…P1-27 — qwr.py (кэш, slice, lint, flow, task, report, бюджет, branch, аренда, guard/release github, токен, unborn, git-версия, словарь): ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16.",',
    '    "P1-12…P1-27 — qwr.py: ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16 (work/p1_negative.py).",')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("passport trimmed:", len(src.encode()))
