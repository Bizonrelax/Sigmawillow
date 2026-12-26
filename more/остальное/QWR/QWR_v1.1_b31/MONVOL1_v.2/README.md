# QWR v1.1 — modular research protocol

Composite version: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (build b30 and up).

QWR is a subject-neutral protocol for a swarm of research agents. The subject is a
claim, not code. The goal is a discovery or a positive shift, fixed so that a human
can find and reuse it a month later having forgotten everything. The protocol itself
contains no subject mathematics: the subject lives only in `fixrealm/`.

This repository root is the upload-ready modular delivery. The single-file monolith
`QWR_v1.1_MONOLITH.md` and the analysis parts `QWR_v1.1_MONVOL*.md` are for analysis only
and must never be uploaded to the live repo; `upgrade` quarantines both.

## Layout

    README.md            this file (English first, Russian below)
    MANIFEST.json        version, file hashes, token estimates, limits
    SELFTEST.md          acceptance mapping and golden cases (Russian)
    .gitignore           analysis artifacts, quarantine, caches, secrets
    qwr/GUIDE.md         detailed human guide (Russian)
    qwr/HANDBOOK.md      handbook: 5-section instruction + reference (Russian)
    qwr/bot/GATE.txt     the only entry point an agent reads
    qwr/bot/dict/        subject.kv address point (%s codes resolve from fixrealm/TERMS.md)
    qwr/bot/roles/       nine role cards + DSL bodies: PLN WRK EUR CHK LIT IDE SYN AUD EDT
    qwr/bot/mod/         seventeen DSL modules (needs + lazy)
    qwr/bot/bin/qwr.py   the instrument (stdlib only)
    qwr/bot/a2a/         tasks, births, locks, ledger, inbox, park, ceiling, sources
    fixrealm/            empty skeleton: cards, data, INDEX, TERMS, JOURNAL, DEPEND, BRANCH

## Quick start for the owner

1. Upload the files of this root into the target repository (Upload file).
2. Put the owner token into the environment variable `QWR_TOKEN` only — never into files or history.
3. Tell the agent: "Read GATE and run resume."
4. The agent runs `python3 qwr/bot/bin/qwr.py resume`; it rebuilds the manifest if needed,
   checks integrity, picks a role from the state slice, and prints `ДАЛЬШЕ: <role> <hint>`.

The agent never asks the human mid-cycle. Unclear things go to the trace with status `blk`.

## Machine layer and human layer

The machine layer (`qwr/bot`: GATE, roles, mod, dict) is English telegraphic DSL with the
operators DIM, IF/THEN/ELSEIF, ELSE, GOTO, GOSUB, RETURN, NEED, DENY, ASSERT, NEXT.
Prose is removed; spaghetti is forbidden; the graph is linted by `qwr.py flow`.
The human layer (README, GUIDE, HANDBOOK, SELFTEST) and the chat answer are detailed Russian.

Hard limit numbers live only in MANIFEST/code, never duplicated in the DSL.
The three protocol dictionaries `%c/%g/%r` are removed; only the subject dictionary `%s`
remains, and it lives in `fixrealm/TERMS.md`, not in the protocol.

## Budgets (estimated tokens, qwr-bytes/1)

    gate <= 3000      role card <= 800     role file <= 2500
    needs per role <= 6000                 slice <= 1500
    decode <= 500     session input <= 18000 (target 12000)

Exceeding a budget is healed by narrowing the slice, never by reading more.
New modules (assume, branch, seed, boot, intake) are lazy: loaded on fact, never in needs.
The estimate qwr-bytes/1 is an estimate, not the platform counter; exact spend comes only
from the platform counter and an estimate is always marked as an estimate.

## Safety invariants

Token only in `QWR_TOKEN`. No force-push to main. No push of red. No protocol edit from an
executor role (only EDT via owner lever). No deletion of cards, traces, births. No renumbering.
No status raise without ground. Not-found is never a discovery. No task without a cost estimate.
A claim is an atomic create without sha; an abandoned lock (older than the lease, no fresh trace)
is released with a trace note and epoch+1; a live foreign lock is never removed.

## Analysis parts (owner workflow)

    python3 qwr/bot/bin/qwr.py vol pack --out parts     # delivery -> self-contained MONVOL parts
    python3 qwr/bot/bin/qwr.py vol check --file parts/QWR_v1.1_MONVOL1.md
    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt
    python3 qwr/bot/bin/qwr.py vol log --file parts/QWR_v1.1_MONVOL1.md --ns "Qwen"  # реестр частей, ТДВ
    python3 qwr/bot/bin/qwr.py vol renumber --dir parts # after a reviewing net split a part
    python3 qwr/bot/bin/qwr.py vol diff --old partsA --new partsB

Send ONE part to a reviewing net; it returns changed files in the same markers and fences.
Each part is <= 200000 bytes (target 150000), carries an identical passport, and every python
fragment passes ast.parse. `vol join` verifies sha256 of every file and refuses on any mismatch.
Parts are analysis artifacts: `.gitignore` lists `*MONVOL*.md`, `upgrade` quarantines them.

## Publication gates (P0)

`publish` and `merge` share one gate: state/verdict come from the recorded report
(`report` writes `a2a/last_report.json`), the stage must be fixed (card/data/JOURNAL/INDEX)
with a Self-check section, and lint must pass. Local mode never prints PUSH OK; the lever
ПУБЛИКУЙ reads real state. Write commands require --role/--owner and a held lock; guard takes
the task from the lock. `claim` counts all live locks against agents_max. `precheck` uses a
whitelisted AST interpreter, not eval. See GUIDE.md (block 26) and SELFTEST.md (group P).

## P1 fixes (block 27)

Stage 3 (b29) closed P1-12…P1-27 in `qwr.py`: the drift cache covers card bodies; `slice.ready`
excludes parked branches; `lint` catches LaTeX, headings deeper than 3, indexed formulas, DEPEND
cycles, stale INDEX.md and missing Self-check, and survives short INDEX rows; `flow` sees GOTO/NEXT
inside IF; `task new` requires cost > 0 and ceiling <= ops_hard_max; `report` requires STATE and
VERDICT, reason <= 10 words, `--exact` only with `--source`; the subject budget is capped at input
18000; `branch` accepts returned and return from open/returned; fresh trace is per task, the lease
is renewed on activity; `guard` reads remote locks in github, `release` refuses a non-dict; the token
goes via GIT_CONFIG env (not git argv), analysis files are excluded with `git rm --cached`
(unborn-safe); selftest gives SKIP with a reason on git < 2.28; the dictionary is subject-only `%s`.
Negative tests `work/p1_negative.py` (not in the delivery): 16/16 on the new delivery, 0/16 on b28.
Permanent regression — selftest group Q.

## P2 fixes and handbook (block 28, stage 4)

Stage 4 (b30) closed P2-29…P2-36: lock-free readers `inbox read`, `task list`, `ledger show`,
`birth list`, `branch get`, `depend get` (P2-30); `INDEX.md`/`CEILING.md` are regenerated after
registry mutations (P2-32); `lint` names the defect «неполнота» (incompleteness), not «сирота»
(P2-33); `doctor`/`selftest --quiet` print only verdict/tally (P2-36); month-later reuse golden:
`prior` finds the card, `card-get` returns the full recipe (P2-34); the SELFTEST.md acceptance table
is honestly mapped to real golden group R (P2-29); new human file `qwr/HANDBOOK.md` — five-section
instruction + reference (P2-35). Negative tests `work/p2_negative.py` (not in the delivery):
4/4 on b30, 0/4 on b29. Permanent regression — selftest group R.

## Monolith part registry (stage 5)

After reviewing any MONVOL part the reviewing net (NS) gives the owner a **TDV** — a ready line for
the manual part registry (e.g. `REESTR_MONVOL.md`, not in the delivery). The tool builds it with
`vol log --file F --ns "NameNS"`: verifies integrity, keeps state in the sidecar
`qwr/bot/a2a/vol_registry.json` and prints a 6-field line (number, created, last checked, check
count, last changed, checked by) + sha256. The owner pastes the line into the registry-md by hand.
Large selftest groups moved to top-level defs; `tokens est` uses tiktoken when available (otherwise
an estimate). Regression — group S (167 PASS).

## Verification

    python3 qwr/bot/bin/qwr.py doctor      # structure, budgets, flow, codes, manifest
    python3 qwr/bot/bin/qwr.py flow        # protocol graph lint (7 checks)
    python3 qwr/bot/bin/qwr.py selftest    # synthetic sandboxes, golden 8/11.7/12.7/17.12/19.5/25/26/27 (167 checks, A–G+P+Q+R+S+V)

All three must end OK. See SELFTEST.md for the acceptance mapping.

---

# QWR v1.1 — модульный протокол исследования (русский)

Композитная версия: `QWR:ALV-1.1_PPV-1.1_TAV-1.1` (сборка b30 и выше).

QWR — предметно-нейтральный протокол для роя исследовательских агентов. Предмет —
утверждение, не код. Цель — открытие или положительный сдвиг, зафиксированный так,
что человек найдёт и переиспользует его через месяц, всё забыв. В самом протоколе
предметной математики нет: предмет живёт только в `fixrealm/`.

Корень репозитория — модульная поставка, готовая к Upload file. Монолит
`QWR_v1.1_MONOLITH.md` и части анализа `QWR_v1.1_MONVOL*.md` — только для анализа,
загружать их в живой репозиторий запрещено; `upgrade` карантинит и то и другое.

## Состав

    README.md            этот файл (английский первый, русский ниже)
    MANIFEST.json        версия, хэши файлов, оценки токенов, лимиты
    SELFTEST.md          соответствие приёмке и золотые случаи
    .gitignore           артефакты анализа, карантин, кэши, секреты
    qwr/GUIDE.md         подробное человеческое руководство
    qwr/HANDBOOK.md      руководство: инструкция из 5 разделов + справочник
    qwr/bot/GATE.txt     единственная точка входа агента
    qwr/bot/dict/        точка адреса subject.kv (коды %s раскрываются из fixrealm/TERMS.md)
    qwr/bot/roles/       девять карточек ролей и DSL-тела: PLN WRK EUR CHK LIT IDE SYN AUD EDT
    qwr/bot/mod/         семнадцать DSL-модулей (needs и lazy)
    qwr/bot/bin/qwr.py   инструмент (только stdlib)
    qwr/bot/a2a/         задачи, рождения, замки, ledger, inbox, park, ceiling, sources
    fixrealm/            пустой каркас: cards, data, INDEX, TERMS, JOURNAL, DEPEND, BRANCH

## Что делать владельцу после Upload file

1. Загрузить файлы этого корня в целевой репозиторий (Upload file).
2. Положить токен владельца только в переменную окружения `QWR_TOKEN` — не в файлы и историю.
3. Сказать агенту: «Читай GATE и выполняй resume».
4. Агент выполняет `python3 qwr/bot/bin/qwr.py resume`: при необходимости пересобирает манифест,
   проверяет целостность, выбирает роль по срезу состояния и печатает `ДАЛЬШЕ: <роль> <подсказка>`.

Агент не задаёт вопросов человеку в середине цикла. Непонятное уходит в след со статусом `blk`.

## Машинный и человеческий слой

Машинный слой (`qwr/bot`: GATE, roles, mod, dict) — английский телеграф с операторами
DIM, IF/THEN/ELSEIF, ELSE, GOTO, GOSUB, RETURN, NEED, DENY, ASSERT, NEXT. Проза убрана,
спагетти запрещён, граф проверяется `qwr.py flow`. Человеческий слой (README, GUIDE, HANDBOOK,
SELFTEST) и ответ в чат — подробный русский.

Числа жёстких лимитов живут только в MANIFEST/коде и не дублируются в DSL. Три протокольных
словаря `%c/%g/%r` удалены; остался только предметный `%s`, и он живёт в `fixrealm/TERMS.md`.

## Бюджеты (оценка токенов, qwr-bytes/1)

    шлюз <= 3000      карточка роли <= 800     ролевой файл <= 2500
    needs роли <= 6000                         срез <= 1500
    расшифровка <= 500                         вход сессии <= 18000 (цель 12000)

Превышение лечится сужением среза, а не дочитыванием. Новые модули (assume, branch, seed,
boot, intake) — lazy: грузятся по факту, не входят в needs. Оценка qwr-bytes/1 — оценка,
не счётчик платформы; точный расход только из счётчика платформы, оценка всегда помечается.

## Инварианты безопасности

Токен только в `QWR_TOKEN`. Без force-push в main. Без пуша красного. Без правки протокола
из роли исполнителя (только EDT по рычагу). Без удаления карточек, следов, рождений.
Без перенумерации. Без повышения статуса без основания. Не найдено — не открытие.
Задача без оценки стоимости не создаётся. Захват — атомарное создание без sha; брошенный
замок (старше аренды, без свежего следа) снимается с записью и эпоха+1; живой чужой не снимать.

## Части монолита (рабочий цикл владельца)

    python3 qwr/bot/bin/qwr.py vol pack --out parts     # поставка -> самодостаточные части MONVOL
    python3 qwr/bot/bin/qwr.py vol check --file parts/QWR_v1.1_MONVOL1.md
    python3 qwr/bot/bin/qwr.py vol join --dir parts --out rebuilt
    python3 qwr/bot/bin/qwr.py vol log --file parts/QWR_v1.1_MONVOL1.md --ns "Qwen"  # реестр частей, ТДВ
    python3 qwr/bot/bin/qwr.py vol renumber --dir parts # после дробления части нейросетью
    python3 qwr/bot/bin/qwr.py vol diff --old partsA --new partsB

В нейросеть отправляется ОДНА часть; она возвращает изменённые файлы в тех же маркерах и оградах.
Каждая часть <= 200000 байт (цель 150000), несёт одинаковый паспорт; каждый python-фрагмент
проходит ast.parse. `vol join` сверяет sha256 каждого файла и отказывает при любом расхождении.
Части — артефакты анализа: `.gitignore` содержит `*MONVOL*.md`, `upgrade` карантинит их.

## Гейты публикации (P0)

`publish` и `merge` идут через один гейт: состояние/вердикт из зафиксированного отчёта
(`report` пишет `a2a/last_report.json`), этап зафиксирован (карточка/data/JOURNAL/INDEX) с
разделом Самопроверка, lint пройден. В local-режиме PUSH OK не печатается; рычаг ПУБЛИКУЙ
читает реальное состояние. Команды записи требуют --role/--owner и живой захват; guard берёт
задачу из замка. `claim` считает все живые замки против agents_max. `precheck` исполняет
предикат AST-интерпретатором, не eval. Подробнее — GUIDE.md (блок 26), SELFTEST.md (группа P).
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
git < 2.28; словарь только предметный %s. Негативные тесты `work/p1_negative.py` (вне поставки): 16/16 на новой
поставке, 0/16 на b28. Постоянная регрессия — группа Q selftest.


## Исправления P2 и руководство (блок 28, этап 4)

Этап 4 (b30) закрыл P2-29…P2-36. Добавлены читатели без захвата: `inbox read`, `task list`,
`ledger show`, `birth list`, `branch get`, `depend get` (P2-30). `INDEX.md` и `CEILING.md`
перегенерируются после мутаций реестров (P2-32). `lint` называет дефект «неполнота», а не
«сирота» (P2-33). `doctor` и `selftest` получили `--quiet` (только вердикт/tally; их вывод —
инструмент EDT/владельца, во вход 18000 Б не входит) (P2-36). Золотой переиспользования через
месяц: `prior` находит карточку, `card-get` отдаёт полный рецепт (P2-34). Таблица приёмки
SELFTEST.md приведена в честное соответствие: блоки 0/20/21/6/17.12 опираются на реальные
golden группы R (P2-29). Новый человеческий файл `qwr/HANDBOOK.md` — инструкция из пяти
разделов и справочник P2-35. Негативные `work/p2_negative.py` (вне поставки): 4/4 на b30, 0/4 на b29.
Постоянная регрессия — группа R selftest.


## Реестр частей монолита (этап 5)

После проверки любой части MONVOL нейросеть (НС) даёт владельцу **ТДВ** — текст для вставки
в ручной реестр частей (напр. `REESTR_MONVOL.md`, в поставку не входит). Инструмент формирует
ТДВ командой `vol log --file F --ns «ИмяНС»`: проверяет целостность, ведёт состояние в sidecar
`qwr/bot/a2a/vol_registry.json` и печатает строку с 6 полями (номер, дата создания, дата
последней проверки, количество проверок, дата последнего изменения, чем проверялось) + sha256.
Владелец вручную вставляет строку в реестр-md. Крупные группы selftest вынесены в top-level
def; `tokens est` использует tiktoken при наличии (иначе оценка). Регрессия — группа S (167 PASS).


## Проверка

    python3 qwr/bot/bin/qwr.py doctor      # структура, бюджеты, flow, коды, манифест
    python3 qwr/bot/bin/qwr.py flow        # линт графа протокола (7 проверок)
    python3 qwr/bot/bin/qwr.py selftest    # синтетические песочницы, золотые 8/11.7/12.7/17.12/19.5/25/26/27 (167, A–G+P+Q+R+S+V)

Все три должны завершиться OK. Соответствие приёмке — в SELFTEST.md.
