# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:70]!r}"
    src = src.replace(old, new)

rep('    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX: P1-12)",',
    '    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и телам карточек: P1-12 закрыт)",')
rep('    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO в IF слеп: P1-17)",',
    '    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF распознаны: P1-17 закрыт)",')
rep('    "depend — основания; cascade — ref/prf по DEPEND (гейтов нет: P0-8/9/10)",',
    '    "depend — основания; cascade — ref/prf по DEPEND с гейтами истины/новизны (P0-8/9/10 закрыты)",')
rep('    "branch — ветки/возвраты (return без роли/статуса: P1-21); budget — оценка против потолка",',
    '    "branch — ветки/возвраты (return из open/returned, статус returned: P1-21 закрыт); budget — оценка против потолка (<=вход 18000: P1-20 закрыт)",')
rep('    "cost — расход record/stats; claim/release — захват/освобождение (фильтр роли обходит лимит: P0-7)",',
    '    "cost — расход record/stats; claim/release — захват/освобождение (лимит по всем замкам, след по своей задаче, аренда продлевается: P0-7/P1-22 закрыты)",')
rep('    "guard — права по путям/intent (задача из --task, роль опциональна: P0-4/5/6)",',
    '    "guard — права по путям/intent (роль+владелец обязательны, задача из замка, удалённые замки в github: P0-4/5/6/P1-23 закрыты)",')
rep('    "task — new/status/get (ceiling сам: P1-18); index/journal/birth/inbox — append-only (P0-10, P1-15)",',
    '    "task — new/status/get (оценка>0, потолок<=hard_max: P1-18 закрыт); index/journal/birth/inbox — append-only (12 колонок, точная строка, повтор x3: P0-10/P1-15 закрыты)",')
rep('    "park — заморозка; report — <=30 строк (дефолт ЗЕЛЕНО: P1-19)",',
    '    "park — заморозка (ready исключает замороженные ветки: P1-13 закрыт); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact с источником: P1-19 закрыт)",')
rep('    "lever — приказы (ПУБЛИКУЙ форсит ЗЕЛЕНО: P0-2); publish/merge — пуш (гейт неполон: P0-1/2/3)",',
    '    "lever — приказы; publish/merge — пуш через гейт отчёта+фиксации+lint (P0-1/2/3 закрыты); токен в env не argv, исключение анализа git rm --cached (P1-24/25 закрыты)",')
rep('    "prior/card-get — прошлые карточки; precheck — на данных (eval обходится: P0-11)",',
    '    "prior/card-get — прошлые карточки; precheck — на данных, AST-белый список вместо eval (P0-11 закрыт)",')
rep('    "lint — фиксации (LaTeX/циклы/короткий INDEX не ловит: P1-14/16); doctor — структура/бюджеты/состав/flow/манифест",',
    '    "lint — фиксации (LaTeX/заголовки/формулы/циклы DEPEND/короткий INDEX/Самопроверка/протухший INDEX.md: P1-14/16 закрыты); doctor — структура/бюджеты/состав/flow/манифест",')
rep('    "selftest — золотые A–G+V на синтетике, без сети",',
    '    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP c причиной (P1-26 закрыт); словарь только %s (P1-27 закрыт)",')

rep('''VOL_DEFECTS = [
    "P0-1…P0-11 — qwr.py (merge, publish, guard, claim, cascade, index, precheck): открыты, этап 2.",
    "P1-12…P1-27 — qwr.py: открыты, этап 3.",
    "P2-28/29/33 — SELFTEST.md; P2-30/32/34/35/36 — qwr.py и доки: открыты, этап 4.",
    "P2-31 — закрыт блоком 25 (vol). Доп. вне C: недетерминизм теста 15.11 — исправлен фильтром INTAKE-<n>.tsv.",
    "Принадлежность дефекта части — по карте частей.",
]''',
'''VOL_DEFECTS = [
    "P0-1…P0-11 — qwr.py (merge, publish, guard, claim, cascade, index, precheck): ЗАКРЫТЫ этапом 2 (b28), блок 26; негативные 18/18.",
    "P1-12…P1-27 — qwr.py (кэш, slice, lint, flow, task, report, бюджет, branch, аренда, guard/release github, токен, unborn, git-версия, словарь): ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16.",
    "P2-28/29/33 — SELFTEST.md; P2-30/32/34/35/36 — qwr.py и доки: открыты, этап 4.",
    "P2-31 — закрыт блоком 25 (vol). Доп. вне C: недетерминизм теста 15.11 — исправлен фильтром INTAKE-<n>.tsv.",
    "Принадлежность дефекта части — по карте частей.",
]''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("passport updated:", len(src.encode()))
