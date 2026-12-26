#!/usr/bin/env python3
"""Этап 1: правка человеческого слоя (README, GUIDE, SELFTEST, .gitignore)."""
import sys

def patch(path, pairs):
    s = open(path, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, f"{path}: ожидал 1 вхождение, нашёл {s.count(old)}: {old[:70]!r}"
        s = s.replace(old, new)
    assert s.endswith("\n") and not s.endswith("\n\n")
    open(path, "w", encoding="utf-8").write(s)
    print("OK", path)

R = "QWR_v1.1/"

patch(R + ".gitignore", [
    ("*MONOLITH*.md\n", "*MONOLITH*.md\n*MONVOL*.md\n"),
])

patch(R + "README.md", [
    ("Composite version: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (build b26 and up).",
     "Composite version: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (build b27 and up)."),
    ("Композитная версия: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (сборка b26 и выше).",
     "Композитная версия: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (сборка b27 и выше)."),
    ("This repository root is the upload-ready modular delivery. The single-file monolith\n"
     "`QWR_v1.1_MONOLITH.md` is for analysis only and must never be uploaded to the live repo.\n",
     "This repository root is the upload-ready modular delivery. The single-file monolith\n"
     "`QWR_v1.1_MONOLITH.md` and the analysis parts `QWR_v1.1_MONVOL*.md` are for analysis only\n"
     "and must never be uploaded to the live repo; `upgrade` quarantines both.\n"),
    ("Корень репозитория — модульная поставка, готовая к Upload file. Монолит\n"
     "`QWR_v1.1_MONOLITH.md` — только для анализа, загружать его в живой репозиторий запрещено.\n",
     "Корень репозитория — модульная поставка, готовая к Upload file. Монолит\n"
     "`QWR_v1.1_MONOLITH.md` и части анализа `QWR_v1.1_MONVOL*.md` — только для анализа,\n"
     "загружать их в живой репозиторий запрещено; `upgrade` карантинит и то и другое.\n"),
    ("## Verification\n",
     "## Analysis parts (owner workflow)\n\n"
     "    python3 qwr/bot/bin/qwr.py vol pack --out parts     # delivery -> self-contained MONVOL parts\n"
     "    python3 qwr/bot/bin/qwr.py vol check --file parts/QWR_v1.1_MONVOL1.md\n"
     "    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt\n"
     "    python3 qwr/bot/bin/qwr.py vol renumber --dir parts # after a reviewing net split a part\n"
     "    python3 qwr/bot/bin/qwr.py vol diff --old partsA --new partsB\n\n"
     "Send ONE part to a reviewing net; it returns changed files in the same markers and fences.\n"
     "Each part is <= 200000 bytes (target 150000), carries an identical passport, and every python\n"
     "fragment passes ast.parse. `vol join` verifies sha256 of every file and refuses on any mismatch.\n"
     "Parts are analysis artifacts: `.gitignore` lists `*MONVOL*.md`, `upgrade` quarantines them.\n\n"
     "## Verification\n"),
    ("## Проверка\n",
     "## Части монолита (рабочий цикл владельца)\n\n"
     "    python3 qwr/bot/bin/qwr.py vol pack --out parts     # поставка -> самодостаточные части MONVOL\n"
     "    python3 qwr/bot/bin/qwr.py vol check --file parts/QWR_v1.1_MONVOL1.md\n"
     "    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt\n"
     "    python3 qwr/bot/bin/qwr.py vol renumber --dir parts # после дробления части нейросетью\n"
     "    python3 qwr/bot/bin/qwr.py vol diff --old partsA --new partsB\n\n"
     "В нейросеть отправляется ОДНА часть; она возвращает изменённые файлы в тех же маркерах и оградах.\n"
     "Каждая часть <= 200000 байт (цель 150000), несёт одинаковый паспорт; каждый python-фрагмент\n"
     "проходит ast.parse. `vol join` сверяет sha256 каждого файла и отказывает при любом расхождении.\n"
     "Части — артефакты анализа: `.gitignore` содержит `*MONVOL*.md`, `upgrade` карантинит их.\n\n"
     "## Проверка\n"),
])

patch(R + "qwr/GUIDE.md", [
    ("    upgrade [--by O] | unpack --file F | migrate | decompile --file F\n",
     "    upgrade [--by O] | unpack --file F | migrate | decompile --file F\n"
     "    vol pack [--max-bytes N] [--target N] [--out D] | vol check --file F | vol join --dir D [--out O]\n"
     "    vol renumber --dir D | vol diff --old D1 --new D2\n"),
    ("→ карантин; MONOLITH и файлы вне EXPECTED_FILES → `qwr/quarantine/`. .gitignore пополняется",
     "→ карантин; MONOLITH/MONVOL и файлы вне EXPECTED_FILES → `qwr/quarantine/`. .gitignore пополняется"),
    ("## Проверка и приёмка\n",
     "## Части монолита для внешнего анализа (блок 25)\n\n"
     "Монолит целиком в нейросеть не отправляется: он режется на самодостаточные части\n"
     "`QWR_v1.1_MONVOL1.md`, `MONVOL2.md`, ... (без ведущих нулей). Цель части 150000 Б, жёсткий\n"
     "предел 200000 Б UTF-8. Рез — только по границам файлов; файл больше цели режется на фрагменты\n"
     "по границам def/class/баннеров «# ----------», никогда внутри функции или строки. Каждый\n"
     "python-фрагмент проходит ast.parse отдельно; фрагменты склеиваются ровно одним \\n, хвост\n"
     "файла — один \\n. Состав части: шапка, одинаковый паспорт (8–12 кБ: цель, карта частей,\n"
     "LIMITS/CEILINGS, G10, оси/роли/FORK_ORDER, контракт инструмента, матрица прав, глоссарий 30,\n"
     "правила возврата, реестр дефектов), задание, таблица состава (файл/байт/sha256/фрагмент),\n"
     "тела в оградах (python для .py, text для остального), json-футер с sha256 целых файлов.\n\n"
     "Рабочий цикл владельца:\n\n"
     "1. `vol pack --out parts` — собрать части из поставки (печать размеров и sha256 частей).\n"
     "2. Отправить в проверяющую нейросеть ОДНУ часть. Она правит только файлы этой части и\n"
     "   возвращает изменённые файлы целиком в тех же маркерах/оградах (правила возврата — в паспорте).\n"
     "3. Принести изменённые части обратно; `vol check --file F` проверяет паспорт, футер, маркеры,\n"
     "   размеры, sha256 тел, непрерывность фрагментов, ast.parse, отсутствие секретов.\n"
     "4. Если нейросеть разрезала часть выше 200000 Б на MONVOLk-1.md/MONVOLk-2.md — `vol renumber --dir D`\n"
     "   делает сквозную нумерацию и чинит шапки/футеры/prev/next.\n"
     "5. `vol join --dir D --out rebuilt` — собрать поставку; sha256 каждого файла сверяется с футером,\n"
     "   при любом расхождении отказ с именем файла. `vol diff --old D1 --new D2` — список изменённых файлов.\n\n"
     "Части — артефакты анализа: `.gitignore` содержит `*MONVOL*.md`, ANALYSIS_PATTERNS тоже,\n"
     "`upgrade` карантинит MONVOL так же, как MONOLITH. `unpack` остаётся совместимым со старым\n"
     "монолитом без фрагментов. Золотые случаи блока 25 — группа V selftest.\n\n"
     "## Проверка и приёмка\n"),
    ("    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G; золотые 8, 11.7, 12.7, 17.12, 19.5",
     "    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+V; золотые 8, 11.7, 12.7, 17.12, 19.5, 25"),
])

patch(R + "SELFTEST.md", [
    ("Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b26.",
     "Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b27."),
    ("    python3 qwr/bot/bin/qwr.py selftest    # группы A-G -> SELFTEST OK\n"
     "    python3 work/test19.py                 # блок 19/6.5 на mock GitHub API -> BLOCK19 OK\n",
     "    python3 qwr/bot/bin/qwr.py selftest    # группы A-G+V -> SELFTEST OK\n"
     "    # блок 19/6.5 покрыт группой F selftest (mock GitHub API); work/test19.py в поставку не входит\n"),
    ("    SELFTEST OK: 99 PASS, 0 FAIL, 0 SKIP\n"
     "    DOCTOR OK, FLOW OK (7/7), BLOCK19 OK (9/9)\n"
     "    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5 — все PASS\n",
     "    SELFTEST OK: __NPASS__ PASS, 0 FAIL, 0 SKIP\n"
     "    DOCTOR OK, FLOW OK (7/7); блок 19 — группа F selftest (work/test19.py вне поставки)\n"
     "    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25 — все PASS\n"),
    ("    24    миграция наследия добавительная                        24.5 миграция %s расшифрован, опора добавлена         PASS\n",
     "    24    миграция наследия добавительная                        24.5 миграция %s расшифрован, опора добавлена         PASS\n"
     "    25    части монолита: резка/проверка/сборка/нумерация/diff   V pack→join побайтно; V check; V отказы; V renumber     PASS\n"),
    ("## Группы песочниц\n",
     "### Блок 25 (vol — части монолита)\n\n"
     "    pack → join побайтно (sha256 каждого файла); каждая часть <= 200000 Б,     PASS\n"
     "    каждый python-фрагмент ast.parse; изменённый байт → join отказывает\n"
     "    с именем файла; пропущенный фрагмент → join отказывает; часть выше\n"
     "    предела → check отказывает; повторная резка мельче валидна и побайтна;\n"
     "    renumber после дробления (3-1/3-2) → сквозная нумерация, check+join OK;\n"
     "    diff называет изменённый файл; MONVOL карантинится upgrade и не\n"
     "    коммитится (.gitignore); unpack совместим с монолитом без фрагментов;\n"
     "    pack отказывает на хвосте не в один \\n; check отказывает на секрете\n\n"
     "## Группы песочниц\n"),
    ("    G  prior/cost/park/intake/migrate/кэш/branch/CORRUPT\n",
     "    G  prior/cost/park/intake/migrate/кэш/branch/CORRUPT\n"
     "    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,\n"
     "       повторная резка, renumber, diff, MONVOL карантин/.gitignore, unpack-совместимость\n"),
])
print("DOCS PATCH OK (SELFTEST __NPASS__ заполнить после финального прогона)")
