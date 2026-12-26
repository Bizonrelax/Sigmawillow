# -*- coding: utf-8 -*-
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "QWR_v1.1")
def patch(rel, pairs):
    p = os.path.join(D, rel); s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, f"{rel}: {s.count(old)} != 1: {old[:60]!r}"
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)
    print(rel, len(s.encode()))

P1_RU = """
## Исправления P1 (блок 27)

Этап 3 (b29) закрыл P1-12…P1-27 в `qwr.py`: кэш дрейфа учитывает тела карточек (не только
INDEX); `slice.ready` исключает замороженные ветки; `lint` не падает IndexError на короткой
строке INDEX и ловит LaTeX, заголовки глубже 3, индексные формулы, циклы DEPEND, протухший
INDEX.md и отсутствие Самопроверки у prf/emp с data; `flow` распознаёт GOTO/NEXT внутри IF;
`task new` требует оценку > 0 и потолок не выше ops_hard_max; `report` требует СОСТОЯНИЕ и
ВЕРДИКТ, причина не длиннее 10 слов, `--exact` только с `--source`; предметный бюджет ограничен
входом 18000; `branch` принимает статус returned и возврат из open/returned; свежий след ищется
по своей задаче, аренда продлевается при активности; `guard` читает удалённые замки в github,
`release` отказывает на не-dict; токен идёт через GIT_CONFIG env (не argv git), исключение
анализ-файлов — `git rm --cached` (работает на unborn-ветке); selftest даёт SKIP c причиной на
git < 2.28; словарь только предметный %s. Негативные тесты `work/p1_negative.py`: 16/16 на новой
поставке, 0/16 на b28. Постоянная регрессия — группа Q selftest.
"""
patch("README.md", [
    ("Composite version: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (build b28 and up).",
     "Composite version: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (build b29 and up)."),
    ("Композитная версия: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (сборка b28 и выше).",
     "Композитная версия: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (сборка b29 и выше)."),
    ("предикат AST-интерпретатором, не eval. Подробнее — GUIDE.md (блок 26), SELFTEST.md (группа P).",
     "предикат AST-интерпретатором, не eval. Подробнее — GUIDE.md (блок 26), SELFTEST.md (группа P)." + P1_RU),
])

patch("SELFTEST.md", [
    ("Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b28. Прогон синтетический:\nпесочницы собираются из EXPECTED_FILES, живой репозиторий не трогается. Git отсутствует —\nSKIP только для merge/secret/monolith; в этой среде git есть, SKIP нет.",
     "Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b29. Прогон синтетический:\nпесочницы собираются из EXPECTED_FILES, живой репозиторий не трогается. Git отсутствует или\nстарше 2.28 — SKIP c причиной для merge/secret/monolith/unborn; в этой среде git 2.39, SKIP нет."),
    ("    python3 qwr/bot/bin/qwr.py selftest    # группы A-G+P+V -> SELFTEST OK",
     "    python3 qwr/bot/bin/qwr.py selftest    # группы A-G+P+Q+V -> SELFTEST OK"),
    ("    SELFTEST OK: 133 PASS, 0 FAIL, 0 SKIP",
     "    SELFTEST OK: 155 PASS, 0 FAIL, 0 SKIP"),
    ("    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26 — все PASS",
     "    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27 — все PASS"),
    ("""    P  P0-1..11: гейт publish/merge из отчёта, фиксация+Самопроверка, guard из замка,
       обязательные роль/владелец, матрица прав, лимит агентов, prf/ref основания,
       гейт истины index, AST-precheck (негативные, падают на b27)""",
     """    P  P0-1..11: гейт publish/merge из отчёта, фиксация+Самопроверка, guard из замка,
       обязательные роль/владелец, матрица прав, лимит агентов, prf/ref основания,
       гейт истины index, AST-precheck (негативные, падают на b27)
    Q  P1-12..27: кэш по телам карточек, ready без замороженных, lint (короткий INDEX/
       LaTeX/циклы), flow GOTO в IF, task cost>0/потолок, report state/verdict/reason/source,
       бюджет<=18000, branch returned, след по задаче+аренда, guard/release github, токен не
       в argv, unborn git rm --cached, git<2.28 SKIP, словарь %s (негативные, падают на b28)"""),
])

P1_GUIDE = """
## Исправления P1 (блок 27)

Этап 3 (b29) закрыл P1-12…P1-27. Кэш дрейфа (`_index_sig`)签名 включает размеры и mtime_ns
тел карточек, а не только INDEX.tsv. `slice.ready` фильтрует задачи замороженных веток.
`lint` безопасно читает колонку data (короткая строка INDEX не роняет IndexError) и добавляет
проверки: LaTeX (`$...$`, `\\(`, `\\frac`…), заголовки глубже 3, индексные формулы (`_{`/`^{`),
циклы DEPEND (обход в глубину), протухший INDEX.md (старее INDEX.tsv), отсутствие раздела
Самопроверка у prf/emp с data. `flow` ищет GOTO через `re.search` (видит переходы внутри IF)
и моделирует NEXT как fall-through; условный GOTO даёт ребра [i+1, метка]. `task new` требует
оценку > 0 и потолок не выше `CEILINGS.ops_hard_max`. `report` требует СОСТОЯНИЕ (ЗЕЛЕНО|КРАСНО)
и ВЕРДИКТ (ПУБЛИКОВАТЬ|НЕ ПУБЛИКОВАТЬ), причина не длиннее 10 слов, `--exact` только с `--source`.
`subject_budget` ограничен `LIMITS.input` (18000). `branch new` принимает статус returned;
`branch return` — только из open/returned. `fresh_trace(owner, task)` ищется по своей задаче;
`_renew_lease` продлевает аренду при task status и report. `guard_check` читает удалённые замки
через `locks_any(api)`; `release` в github отказывает, если замок не dict. Токен merge передаётся
через `GIT_CONFIG_COUNT/KEY_0/VALUE_0` в env, не в argv; исключение анализ-файлов — `git rm
--cached` (работает на unborn-ветке, в отличие от `git reset HEAD` на старом git). selftest
проверяет версию git (`_git_version_ok` >= 2.28) и даёт SKIP c причиной. `load_dicts` грузит
только предметный слой %s (TERMS.md); слои %c/%g/%r удалены. Негативные тесты
`work/p1_negative.py`: 16/16 на b29, 0/16 на b28. Постоянная регрессия — группа Q selftest.
"""
P1_GUIDE = P1_GUIDE.replace("签名 ", "")
patch("qwr/GUIDE.md", [
    ("группа P selftest (негативные, обязаны падать на b27).",
     "группа P selftest (негативные, обязаны падать на b27)." + P1_GUIDE),
    ("    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+P+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26",
     "    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+P+Q+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27"),
])
print("docs updated")
