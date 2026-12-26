import io, sys
def edit(path, old, new, n=1):
    s = open(path, encoding='utf-8').read()
    c = s.count(old)
    assert c == n, f"{path}: expected {n} occurrence(s), found {c} for: {old[:70]!r}"
    s = s.replace(old, new)
    open(path, 'w', encoding='utf-8').write(s)
    print(f"OK {path}: {old[:60]!r}...")

H='qwr/HANDBOOK.md'; G='qwr/GUIDE.md'; R='README.md'; S='SELFTEST.md'

# ---------- HANDBOOK ----------
edit(H, "Источник истины о протоколе — монолит;\nэтот файл объясняет, как им пользоваться, не подменяя его.",
        "Источник истины о протоколе — поставка (код `qwr/bot/bin/qwr.py` и MANIFEST.json);\nмонолит и части MONVOL — артефакты анализа. Этот файл объясняет, как пользоваться\nпоставкой, не подменяя её.")
edit(H, "**Запуск иbootstrap.**", "**Запуск и bootstrap.**")
edit(H, "3. `need` / `slice` — что нужно и какой срез работы (≤1500 Б).",
        "3. `need --role R` / `slice` — что нужно и какой срез работы (≤1500 Б).")
edit(H, "4. `task new --id T.. --role R --owner .. --block A..-A.. --cost .. --artifact ..\n   --accept .. --question .. --branch B..` — задача с потолком операций.",
        "4. `task new --id T.. --role PLN --owner .. --block A..-A.. --cost .. --artifact ..\n   --accept .. --question .. --branch B..` — задача с потолком операций;\n   создание задач — только PLN (create_only a2a/tasks/).")
edit(H, "5. Работа с карточками: `card`, `index append` (12 колонок), `depend add`,\n   `cascade ref|prf`, `branch new|return|exhaust`. Истина и новизна ортогональны.",
        "5. Карточка fixrealm создаётся файлом через `guard --intent create` (cards —\n   create_only); `card --role R` читает карточку роли, не карточку fixrealm.\n   Реестры: `index append` (12 колонок), `depend add`, `cascade ref|prf`,\n   `branch new|return|exhaust`. Истина и новизна ортогональны.")
edit(H, "6. `guard --role R --paths .. --intent write` — проверка прав ДО записи.",
        "6. `guard --role R --owner O --paths .. --intent create|write|append` — проверка прав ДО записи.")
edit(H, "7. `report --state .. --verdict .. --reason ..` — отчёт (reason ≤10 слов).\n   `report --exact` требует `--source`. Вердикт ЗЕЛЕНО/ПУБЛИКОВАТЬ для публикации.",
        "7. `report --role R --owner O --state .. --verdict .. --reason ..` — отчёт (reason ≤10 слов).\n   `report --exact` требует `--source`. Для публикации две оси раздельно:\n   СОСТОЯНИЕ: ЗЕЛЕНО и ВЕРДИКТ: ПУБЛИКОВАТЬ.")
edit(H, "9. `publish` / `merge` — только через гейт (штамп версии, провенанс, JOURNAL,\n   data-артефакт, INDEX-строка, last_report). Токен — через GIT_CONFIG_COUNT, не в файлах.",
        "9. `publish` / `merge` — только через гейт: состояние/вердикт из last_report,\n   фиксация этапа (карточка/data/JOURNAL/INDEX), Самопроверка у prf/emp с data,\n   lint пройден; local без PUSH OK. Токен — через GIT_CONFIG_COUNT, не в файлах.")
edit(H, "- `selftest` — 165 проверок, группы A–G + P(P0) + Q(P1) + R(P2) + V(vol).",
        "- `selftest` — 167 проверок, группы A–G + P(P0) + Q(P1) + R(P2) + S(этап 5) + V(vol).")
edit(H, "(work/p0_negative.py, p1_negative.py, p2_negative.py).",
        "(work/p0_negative.py, p1_negative.py, p2_negative.py — вне поставки).")
edit(H, "- Негативные тесты work/p*_negative.py против baseline",
        "- Негативные тесты work/p*_negative.py (вне поставки) против baseline")
edit(H, "| Force-push в main / пуш красного | гейт publish/merge: вердикт ЗЕЛЕНО, штамп версии, провенанс |",
        "| Force-push в main / пуш красного | гейт publish/merge: СОСТОЯНИЕ ЗЕЛЕНО + ВЕРДИКТ ПУБЛИКОВАТЬ из отчёта, фиксация, lint |")
edit(H, "- **BRANCH.tsv:** point, question, state (open/returned/exhausted), returns, by, at.",
        "- **BRANCH.tsv:** point, card, question, parent, depth, branches_tried, status\n  (open|done|park|ref|ann|returned), next_angles, at; exhaust переводит ветку в park.")
edit(H, "- **BIRTHS.tsv:** owner, role, task, at. **inbox.jsonl:** from, to, kind, text, at.",
        "- **BIRTHS.tsv** (a2a/births/): owner, role, task, at (4 колонки).\n  **inbox.jsonl:** from, to, kind, text, at (5 колонок).")
edit(H, "- **idle** — нет ready, open_q, debt_chk, живых замков.",
        "- **idle** — ready_n=0, open_q=0, debt_chk=0, agents=0, lit_active=0, return_due=0.")
edit(H, "- **Этап (stage)** — стадия развития протокола (этап 1 vol, этап 2 P0, этап 3 P1,\n  этап 4 P2+доки).",
        "- **Этап (stage)** — стадия развития протокола (этап 1 vol, этап 2 P0, этап 3 P1,\n  этап 4 P2+доки, этап 5 реестр частей и учёт токенов).")
edit(H, "- Сброс песочницы: удалить fixrealm/, qwr/bot/a2a/, qwr/quarantine/, __pycache__;\n  `init` пересоздаёт скелет. Протокольные файлы не трогать.",
        "- Сброс песочницы: удалить fixrealm/, qwr/bot/a2a/, qwr/quarantine/, __pycache__;\n  `init` пересоздаёт скелет. Протокольные файлы не трогать. Только синтетическая\n  песочница/копия: в живом репозитории такое удаление запрещено (G10 — карточки,\n  следы, рождения не удаляются).")
print("HANDBOOK scalar edits done")
