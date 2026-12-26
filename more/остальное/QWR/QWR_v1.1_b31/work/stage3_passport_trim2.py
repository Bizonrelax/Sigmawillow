# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new):
    global src
    assert src.count(old) == 1, f"{src.count(old)} != 1: {old[:60]!r}"
    src = src.replace(old, new)

OLD = '''VOL_CONTRACT = [
    "manifest — sha256 состава: CORRUPT/UPDATE/OK",
    "tokens — оценка байт→токенов, не счётчик платформы",
    "dict — %s из TERMS, lint кодов; card/need — карточка, needs+lazy",
    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и телам карточек)",
    "resume — init+manifest+doctor+развилка; первая команда агента",
    "upgrade — манифест, карантин MONOLITH/MONVOL, .gitignore",
    "unpack — монолит без фрагментов по маркерам «Файл `путь`»",
    "vol pack/check/join/renumber/diff — части монолита (блок 25)",
    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF видны)",
    "depend — основания; cascade — ref/prf по DEPEND с гейтами истины/новизны",
    "branch — ветки/возвраты (return из open/returned, статус returned); budget — оценка против потолка (<=18000)",
    "ceiling — мягкие потолки; intake — черновик источника, только чтение",
    "cost — расход record/stats; claim/release — захват/освобождение (лимит по всем замкам, след по задаче, аренда продлевается)",
    "guard — права по путям/intent (роль+владелец обязательны, задача из замка, удалённые замки в github)",
    "task — new/status/get (оценка>0, потолок<=hard_max); index/journal/birth/inbox — append-only (12 колонок, точная строка, x3)",
    "park — заморозка (ready без замороженных); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact с источником)",
    "lever — приказы; publish/merge — пуш через гейт отчёта+фиксации+lint; токен в env не argv, исключение git rm --cached",
    "prior/card-get — прошлые карточки; precheck — на данных, AST-белый список вместо eval",
    "lint — фиксации (LaTeX/заголовки/формулы/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor — структура/бюджеты/состав/flow/манифест",
    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP; словарь только %s",
]'''
NEW = '''VOL_CONTRACT = [
    "manifest — sha256 состава: CORRUPT/UPDATE/OK",
    "tokens — оценка байт→токенов, не счётчик платформы",
    "dict — %s из TERMS, lint кодов; card/need — карточка, needs+lazy",
    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX и карточкам)",
    "resume — init+manifest+doctor+развилка; первая команда агента",
    "upgrade — манифест, карантин MONOLITH/MONVOL, .gitignore",
    "unpack — монолит без фрагментов по маркерам «Файл `путь`»",
    "vol pack/check/join/renumber/diff — части монолита (блок 25)",
    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO/NEXT в IF)",
    "depend — основания; cascade — ref/prf по DEPEND (гейты истины/новизны)",
    "branch — ветки/возвраты (return из open/returned, returned); budget — оценка против потолка (<=18000)",
    "ceiling — мягкие потолки; intake — черновик источника, только чтение",
    "cost — расход record/stats; claim/release — захват/освобождение (лимит по замкам, след по задаче, аренда)",
    "guard — права по путям/intent (роль+владелец, задача из замка, github-замки)",
    "task — new/status/get (оценка>0, потолок<=hard_max); index/journal/birth/inbox — append-only (12 колонок, x3)",
    "park — заморозка (ready без замороженных); report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ обязательны, причина<=10, exact+source)",
    "lever — приказы; publish/merge — гейт отчёта+фиксации+lint; токен в env, исключение git rm --cached",
    "prior/card-get — прошлые карточки; precheck — на данных (AST-белый список)",
    "lint — фиксации (LaTeX/циклы/короткий INDEX/Самопроверка/протухший INDEX.md); doctor — структура/бюджеты/состав/flow",
    "selftest — золотые A–G+V+P+Q на синтетике, без сети; git<2.28 SKIP; словарь %s",
]'''
rep(OLD, NEW)
rep('    "P0-1…P0-11 — qwr.py (merge, publish, guard, claim, cascade, index, precheck): ЗАКРЫТЫ этапом 2 (b28), блок 26; негативные 18/18.",',
    '    "P0-1…P0-11 — qwr.py: ЗАКРЫТЫ этапом 2 (b28), блок 26; негативные 18/18.",')
rep('    "P1-12…P1-27 — qwr.py: ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16 (work/p1_negative.py).",',
    '    "P1-12…P1-27 — qwr.py: ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16.",')
rep('    "P2-31 — закрыт блоком 25 (vol). Доп. вне C: недетерминизм теста 15.11 — исправлен фильтром INTAKE-<n>.tsv.",',
    '    "P2-31 — закрыт блоком 25 (vol). Доп: недетерминизм 15.11 исправлен (INTAKE-<n>.tsv).",')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("passport trim2:", len(src.encode()))
