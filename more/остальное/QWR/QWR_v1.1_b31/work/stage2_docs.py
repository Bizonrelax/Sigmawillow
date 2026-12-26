# -*- coding: utf-8 -*-
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "QWR_v1.1")
def patch(rel, reps):
    p = os.path.join(D, rel); t = open(p, encoding="utf-8").read()
    for old, new, n in reps:
        assert t.count(old) == n, f"{rel}: {t.count(old)} != {n}: {old[:70]!r}"
        t = t.replace(old, new)
    open(p, "w", encoding="utf-8").write(t); print(rel, "OK", len(t.encode()))

patch("SELFTEST.md", [
    ("сборка b27.", "сборка b28.", 1),
    ("# группы A-G+V -> SELFTEST OK", "# группы A-G+P+V -> SELFTEST OK", 1),
    ("SELFTEST OK: 113 PASS, 0 FAIL, 0 SKIP", "SELFTEST OK: 133 PASS, 0 FAIL, 0 SKIP", 1),
    ("Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25 — все PASS",
     "Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26 — все PASS", 1),
    ("## Группы песочниц",
     "### Блок 26 (P0 — гейты публикации и прав)\n\n"
     "    publish/merge — общий гейт: состояние/вердикт из отчёта, фиксация      PASS\n"
     "    этапа (карточка/data/JOURNAL/INDEX), precheck-Самопроверка, lint;\n"
     "    local не печатает PUSH OK; рычаг ПУБЛИКУЙ не форсит ЗЕЛЕНО;\n"
     "    guard берёт задачу из замка; роль/владелец обязательны в depend/\n"
     "    cascade/ceiling/branch/intake/cost/task/index/journal/inbox; матрица\n"
     "    прав покрыла DEPEND/BRANCH/ceiling/CASCADE/CEIL/COST/PRECHECK/INTAKE,\n"
     "    cascade создаёт CASCADE с intent=create; лимит агентов по всем живым\n"
     "    замкам; prf требует CHK другим агентом (V<n>.md), ref — контрпример;\n"
     "    index гейтит emp→prf; precheck — AST-интерпретатор вместо eval\n\n"
     "## Группы песочниц", 1),
    ("    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,",
     "    P  P0-1..11: гейт publish/merge из отчёта, фиксация+Самопроверка, guard из замка,\n"
     "       обязательные роль/владелец, матрица прав, лимит агентов, prf/ref основания,\n"
     "       гейт истины index, AST-precheck (негативные, падают на b27)\n"
     "    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,", 1),
])

patch("qwr/GUIDE.md", [
    ("группы A–G+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25",
     "группы A–G+P+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26", 1),
    ("## Проверка и приёмка",
     "## Гейты P0 (блок 26)\n\n"
     "Публикация и слияние идут через один гейт `_publish_gate`: состояние и вердикт берутся\n"
     "из зафиксированного отчёта (`report` пишет `a2a/last_report.json`), этап должен быть\n"
     "зафиксирован (карточка/вердикт, data, JOURNAL, INDEX), у публикуемых prf/emp-карточек с\n"
     "data обязателен раздел Самопроверка (precheck-фиксация), lint должен пройти. В local-режиме\n"
     "пуш не выполняется и PUSH OK не печатается; рычаг ПУБЛИКУЙ читает реальное состояние, а не\n"
     "форсит ЗЕЛЕНО. Команды записи (depend/cascade/ceiling/branch/intake/cost/task/index/journal/\n"
     "inbox) требуют --role/--owner и живой захват; guard берёт задачу из замка, а не из CLI.\n"
     "Матрица прав в карточках покрыла DEPEND/BRANCH/ceiling/sources/CASCADE/CEIL/COST/PRECHECK/\n"
     "INTAKE; cascade создаёт заключение с intent=create. claim считает все живые замки против\n"
     "agents_max (task-замок не обходит лимит). prf требует письменного доказательства и закрытой\n"
     "CHK другим агентом (data/V<n>.md, владелец ≠ автор, непустое тело); ref — артефакта-\n"
     "контрпримера; index append гейтит переходы истины (emp→prf, prf→ref). precheck исполняет\n"
     "предикат AST-интерпретатором с белым списком операций вместо eval. Золотые случаи блока 26 —\n"
     "группа P selftest (негативные, обязаны падать на b27).\n\n"
     "## Проверка и приёмка", 1),
])

patch("README.md", [
    ("(build b27 and up).", "(build b28 and up).", 1),
    ("(сборка b27 и выше).", "(сборка b28 и выше).", 1),
    ("## Verification",
     "## Publication gates (P0)\n\n"
     "`publish` and `merge` share one gate: state/verdict come from the recorded report\n"
     "(`report` writes `a2a/last_report.json`), the stage must be fixed (card/data/JOURNAL/INDEX)\n"
     "with a Self-check section, and lint must pass. Local mode never prints PUSH OK; the lever\n"
     "ПУБЛИКУЙ reads real state. Write commands require --role/--owner and a held lock; guard takes\n"
     "the task from the lock. `claim` counts all live locks against agents_max. `precheck` uses a\n"
     "whitelisted AST interpreter, not eval. See GUIDE.md (block 26) and SELFTEST.md (group P).\n\n"
     "## Verification", 1),
    ("## Проверка",
     "## Гейты публикации (P0)\n\n"
     "`publish` и `merge` идут через один гейт: состояние/вердикт из зафиксированного отчёта\n"
     "(`report` пишет `a2a/last_report.json`), этап зафиксирован (карточка/data/JOURNAL/INDEX) с\n"
     "разделом Самопроверка, lint пройден. В local-режиме PUSH OK не печатается; рычаг ПУБЛИКУЙ\n"
     "читает реальное состояние. Команды записи требуют --role/--owner и живой захват; guard берёт\n"
     "задачу из замка. `claim` считает все живые замки против agents_max. `precheck` исполняет\n"
     "предикат AST-интерпретатором, не eval. Подробнее — GUIDE.md (блок 26), SELFTEST.md (группа P).\n\n"
     "## Проверка", 1),
])
print("DOCS OK")
