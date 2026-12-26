# -*- coding: utf-8 -*-
"""Надёжный патч доков этапа 4+5 (SELFTEST/GUIDE/README) из чистого b29. assert count==1."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEL = os.path.join(ROOT, "QWR_v1.1")
def patch(rel, reps):
    p = os.path.join(DEL, rel)
    t = open(p, encoding="utf-8").read()
    for old, new, *cnt in reps:
        n = cnt[0] if cnt else 1
        assert t.count(old) == n, f"{rel}: {t.count(old)} != {n}: {old[:70]!r}"
        t = t.replace(old, new)
    open(p, "w", encoding="utf-8").write(t)
    print("patched", rel, len(t.encode()))

# ---------------- SELFTEST.md ----------------
patch("SELFTEST.md", [
    ("сборка b29. Прогон", "сборка b30. Прогон"),
    ("# группы A-G+P+Q+V -> SELFTEST OK", "# группы A-G+P+Q+R+S+V -> SELFTEST OK"),
    ("    SELFTEST OK: 155 PASS, 0 FAIL, 0 SKIP\n    DOCTOR OK, FLOW OK (7/7); блок 19 — группа F selftest (work/test19.py вне поставки)\n    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27 — все PASS",
     "    SELFTEST OK: 167 PASS, 0 FAIL, 0 SKIP\n    DOCTOR OK, FLOW OK (7/7); блок 19 — группа F selftest (work/test19.py вне поставки)\n    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27 — все PASS\n    P2 (этап 4): группа R — читатели, регенерация, «неполнота», quiet, переиспользование,\n    честные golden блоков 0/20/21/6/17.12 (P2-29). Этап 5: группа S — реестр частей (vol log),\n    учёт токенов. Негативные work/p2_negative.py: 4/4 на b30, 0/4 на b29."),
    ("A lint полной карточки; lint ловит сироту", "Q P1-16 LaTeX; R P2-33 lint «неполнота»"),
    ("A захват 201/422; 19.5 снятие брошенного", "A захват 201/422; 19.5 github; R P2-29 локальный"),
    ("A срез idle/cards_n/debt_lit", "R P2-29 def/резерв исключены; A срез"),
    ("A doctor; guard без захвата отказывает", "R P2-29 EDT без рычага/init×2; A doctor"),
    ("    серия без сдвига: поднятие отклонено; ВЫКЛ соблюдается в новой сессии",
     "    серия без сдвига: поднятие отклонено; ВЫКЛ соблюдается в новой сессии\n    (дефицит без списка файлов — R P2-29: проверка вынесена до расчёта дефицита, достижима)"),
    ("    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,\n       повторная резка, renumber, diff, MONVOL карантин/.gitignore, unpack-совместимость",
     "    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,\n       повторная резка, renumber, diff, MONVOL карантин/.gitignore, unpack-совместимость\n    R  P2 (этап 4): P2-30 читатели (inbox read/task list/ledger show/birth list/branch get/\n       depend get), P2-32 регенерация INDEX.md/CEILING.md, P2-33 lint «неполнота» (не «сирота»),\n       P2-36 doctor/selftest --quiet, P2-34 переиспользование через месяц, P2-29 честные golden\n       блоков 20 (def/резерв исключены), 21 (EDT без рычага/init идемпотентен), 6 (локальный\n       эпоха+1), 17.12 (дефицит без списка файлов). Негативные work/p2_negative.py падают на b29.\n    S  этап 5: vol log — ТДВ реестра частей с 6 полями, НС, накопительный счётчик проверок;\n       tokens est офлайн помечен как оценка (хук tiktoken при наличии). Крупные группы P/Q/R/V\n       вынесены в top-level def (cmd_selftest уменьшен, резка по def безопаснее)."),
])

# ---------------- GUIDE.md ----------------
P2_GUIDE = """Постоянная регрессия — группа Q selftest.


## Исправления P2 и руководство (блок 28, этап 4)

Этап 4 (b30) закрыл P2-29…P2-36. Читатели без захвата (P2-30): `inbox read`, `task list`,
`ledger show`, `birth list`, `branch get --point`, `depend get --id`. `INDEX.md`/`CEILING.md`
перегенерируются после мутаций реестров (P2-32): index append, cascade ref/prf, ceiling
set/auto/close. `lint` называет дефект «неполнота», а не «сирота» (P2-33); «осиротевший файл»
в doctor/upgrade оставлен (это правда orphan-файл протокола). `doctor --quiet`/`selftest --quiet`
печатают только вердикт/tally (P2-36); их вывод — инструмент EDT/владельца, во вход агента
18000 Б не входит. Золотой переиспользования через месяц (P2-34): `prior` находит карточку,
`card-get` отдаёт полный рецепт и Самопроверку без пересчёта. Таблица приёмки SELFTEST.md
приведена в честное соответствие (P2-29): блоки 0/20/21/6/17.12 опираются на реальные golden
группы R. Новый файл `qwr/HANDBOOK.md` — инструкция из пяти разделов и справочник P2-35
(модель угроз, ADR, схемы TSV/JSON, сквозной пример, troubleshooting, метрики, определения
этап/задача/цикл, root reset). Негативные `work/p2_negative.py`: 4/4 на b30, 0/4 на b29.
Постоянная регрессия — группа R selftest.


## Реестр частей монолита и учёт токенов (этап 5)

Реестр частей — ручной файл владельца (напр. `REESTR_MONVOL.md`, в поставку не входит).
После проверки любой части НС даёт **ТДВ** (текст для вставки) — готовую строку с 6 полями:
номер, дата создания, дата последней проверки, количество проверок, дата последнего изменения,
чем проверялось (какая НС); плюс sha256. Инструмент формирует ТДВ командой:

    python3 qwr/bot/bin/qwr.py vol log --file QWR_v1.1_MONVOLk.md --ns "ИмяНС"

`vol log` проверяет целостность части (`_vol_verify`), ведёт состояние в sidecar
`qwr/bot/a2a/vol_registry.json` (счётчик проверок накопительный; дата создания — mtime при
первой регистрации; дата последнего изменения — при смене sha256; дата последней проверки и
НС — текущие) и печатает строку ТДВ. Владелец вручную вставляет/заменяет строку части в
реестре-md. Реестр остаётся ручным: инструмент только считает и печатает, не пишет реестр-md.

Крупные группы selftest (P/Q/R/V) вынесены в отдельные top-level функции `_st_group_*` —
`cmd_selftest` уменьшен, резка монолита по границам def безопаснее. `tokens est` использует
tiktoken, если он доступен (пометка «точно tiktoken»); офлайн — прежняя оценка qwr-bytes/1.
Постоянная регрессия — группа S selftest (167 PASS).
"""
patch("qwr/GUIDE.md", [
    ("    README.md, SELFTEST.md    человеческий слой\n",
     "    README.md, SELFTEST.md    человеческий слой\n    qwr/HANDBOOK.md           руководство: 5 разделов инструкции + справочник (P2-35)\n"),
    ("    doctor [--measure]                     структура, бюджеты, flow, коды, манифест",
     "    doctor [--measure] [--quiet]           структура, бюджеты, flow, коды, манифест"),
    ("    selftest                               синтетические песочницы и золотые случаи",
     "    selftest [--quiet]                     синтетические песочницы и золотые случаи (167)"),
    ("    task get --id T\n",
     "    task get --id T | task list            читатели без захвата (P2-30)\n    ledger show                            реестр расхода по задачам (P2-30)\n"),
    ("    birth --owner O --role R [--task T]\n",
     "    birth --owner O --role R [--task T] | birth list\n"),
    ("    inbox --from F --to T --kind K --text X\n",
     "    inbox --from F --to T --kind K --text X | inbox read\n"),
    ("    depend add --id C --base A,B --by O | depend list",
     "    depend add --id C --base A,B --by O | depend list | depend get --id C"),
    ("    branch list | branch return --point P --angle A --by O | branch exhaust --point P --reason R",
     "    branch list | branch get --point P | branch return --point P --angle A --by O | branch exhaust --point P --reason R"),
    ("    vol renumber --dir D | vol diff --old D1 --new D2\n",
     "    vol renumber --dir D | vol diff --old D1 --new D2\n    vol log --file F --ns «ИмяНС»         реестр частей: состояние + ТДВ для ручной вставки\n"),
    ("Постоянная регрессия — группа Q selftest.\n", P2_GUIDE),
    ("    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+P+Q+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27",
     "    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+P+Q+R+S+V (167); золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27"),
])

# ---------------- README.md ----------------
P2_README = """поставке, 0/16 на b28. Постоянная регрессия — группа Q selftest.


## Исправления P2 и руководство (блок 28, этап 4)

Этап 4 (b30) закрыл P2-29…P2-36. Добавлены читатели без захвата: `inbox read`, `task list`,
`ledger show`, `birth list`, `branch get`, `depend get` (P2-30). `INDEX.md` и `CEILING.md`
перегенерируются после мутаций реестров (P2-32). `lint` называет дефект «неполнота», а не
«сирота» (P2-33). `doctor` и `selftest` получили `--quiet` (только вердикт/tally; их вывод —
инструмент EDT/владельца, во вход 18000 Б не входит) (P2-36). Золотой переиспользования через
месяц: `prior` находит карточку, `card-get` отдаёт полный рецепт (P2-34). Таблица приёмки
SELFTEST.md приведена в честное соответствие: блоки 0/20/21/6/17.12 опираются на реальные
golden группы R (P2-29). Новый человеческий файл `qwr/HANDBOOK.md` — инструкция из пяти
разделов и справочник P2-35. Негативные `work/p2_negative.py`: 4/4 на b30, 0/4 на b29.
Постоянная регрессия — группа R selftest.


## Реестр частей монолита (этап 5)

После проверки любой части MONVOL нейросеть (НС) даёт владельцу **ТДВ** — текст для вставки
в ручной реестр частей (напр. `REESTR_MONVOL.md`, в поставку не входит). Инструмент формирует
ТДВ командой `vol log --file F --ns «ИмяНС»`: проверяет целостность, ведёт состояние в sidecar
`qwr/bot/a2a/vol_registry.json` и печатает строку с 6 полями (номер, дата создания, дата
последней проверки, количество проверок, дата последнего изменения, чем проверялось) + sha256.
Владелец вручную вставляет строку в реестр-md. Крупные группы selftest вынесены в top-level
def; `tokens est` использует tiktoken при наличии (иначе оценка). Регрессия — группа S (167 PASS).
"""
patch("README.md", [
    ("(build b29 and up)", "(build b30 and up)"),
    ("(сборка b29 и выше)", "(сборка b30 и выше)"),
    ("    qwr/GUIDE.md         detailed human guide (Russian)\n",
     "    qwr/GUIDE.md         detailed human guide (Russian)\n    qwr/HANDBOOK.md      handbook: 5-section instruction + reference (Russian)\n"),
    ("    qwr/GUIDE.md         подробное человеческое руководство\n",
     "    qwr/GUIDE.md         подробное человеческое руководство\n    qwr/HANDBOOK.md      руководство: инструкция из 5 разделов + справочник\n"),
    ("The human layer (README, GUIDE, SELFTEST) and the chat answer are detailed Russian.",
     "The human layer (README, GUIDE, HANDBOOK, SELFTEST) and the chat answer are detailed Russian."),
    ("Человеческий слой (README, GUIDE,", "Человеческий слой (README, GUIDE, HANDBOOK,"),
    ("поставке, 0/16 на b28. Постоянная регрессия — группа Q selftest.\n", P2_README),
    ("    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt\n",
     "    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt\n    python3 qwr/bot/bin/qwr.py vol log --file parts/QWR_v1.1_MONVOL1.md --ns \"Qwen\"  # реестр частей, ТДВ\n", 2),
])
print("ALL DOCS PATCHED")
