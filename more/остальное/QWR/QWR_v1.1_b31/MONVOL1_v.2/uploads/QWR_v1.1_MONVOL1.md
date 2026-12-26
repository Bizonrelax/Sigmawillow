# QWR v1.1 — МОНОЛИТ, ЧАСТЬ 1 ИЗ 5
НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ. Только анализ.
composite: QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31 | байт: 111445 | предел: 200000 | цель: 150000

## Паспорт части (одинаковый во всех частях, 8–12 кБ)

### Цель протокола
Открытие или положительный сдвиг, зафиксированный так, что человек найдёт и переиспользует его через месяц, всё забыв.

### Карта частей
- MONVOL1 — человеческий слой: README.md, qwr/GUIDE.md, qwr/HANDBOOK.md, SELFTEST.md, .gitignore
- MONVOL2 — машинный DSL: GATE.txt, dict/subject.kv, 9 карточек ролей, 17 модулей
- MONVOL3 — qwr.py: фрагмент 1/3
- MONVOL4 — qwr.py: фрагмент 2/3
- MONVOL5 — qwr.py: фрагмент 3/3
Часть самодостаточна: у проверяющей нейросети может не быть доступа к репозиторию и другим частям.
Сборка QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31; предел 200000 Б, цель 150000 Б; рез по границам файлов/def/class/баннеров.

### LIMITS и CEILINGS
Жёсткие лимиты накладных (никогда не поднимаются; правка только EDT):
| ключ | предел |
|---|---|
| gate | 3000 |
| card | 800 |
| role | 2500 |
| needs | 6000 |
| slice | 1500 |
| decode | 500 |
| input | 18000 |
| input_target | 12000 |
Потолки безопасности и экономические дефолты (мягкий бюджет — a2a/ceiling.tsv):
| ключи | значения |
|---|---|
| ops, ops_hard_max | 1e+07, 2e+07 |
| sec, mem_mb, out_mb | 120, 512, 5 |
| cheap, khi_max, lease_min | 100000, 12, 60 |
| agents_max, cnd_depth, assume_open | 3, 3, 5 |
| cnd_share, cnd_share_min_cards | 0.3, 10 |
| branch_depth, branch_returns, assume_deadline | 4, 3, 5 |
| lit_threshold, syn_cards, subject_default | 1, 8, 8000 |
| window_tokens, reserve_tokens | 200000, 20000 |
| auto_window_h, auto_per_branch | 24, 3 |
| stages_no_shift_park, no_shift_ban | 3, 2 |

### Инварианты G10 (никогда, не отменяются рычагом)
- токен в файлах/истории; force-push в main; пуш красного; правка протокола не-EDT
- удаление карточек/следов/рождений; перенумерация
- повышение статуса без основания; «не найдено» как открытие
- задача без оценки стоимости; чужие роли/словари целиком
- выдуманная работа; вопросы владельцу посреди цикла
- оценка как точный расход; «эврика» как статус истины

### Оси, роли, развилка
Истина: def определение, prf доказано, emp эмпирически, hyp гипотеза, opn мнение, ref опровергнуто, ann аннулировано.
Новизна: cls классика, knw известно, nfd не найдено в литературе (>=2 источника с датой, иначе unc), unc не проверялось.
emp→prf: письменное доказательство + CHK другим агентом; prf→ref: только явный контрпример.
Роли: PLN план; WRK исполнение; EUR гипотезы; CHK проверка; LIT литература; IDE посев; SYN обзор; AUD аудит дрейфа; EDT правка протокола.
FORK_ORDER (канон, источник — код): CHK→LIT→PLN→AUD→EUR→WRK→SYN→IDE; EDT вне развилки, по рычагу.

### Контракт инструмента (что реально проверяет сегодня)
- manifest — sha256 состава: CORRUPT/UPDATE/OK
- tokens — оценка байт→токенов, не счётчик
- dict — %s из TERMS, lint кодов; card/need — карточка, needs+lazy
- init — каркас; slice — срез (кэш дрейфа)
- resume — init+manifest+doctor+развилка; первая команда агента
- upgrade — манифест, карантин MONOLITH/MONVOL, .gitignore
- unpack — монолит без фрагментов по маркерам «Файл `путь`»
- vol pack/check/join/renumber/diff/log — части; log — реестр частей, ТДВ (блок 25)
- migrate — наследие; decompile — русский DSL; flow — граф (7 проверок)
- depend — add/list/get; cascade — ref/prf по DEPEND (гейты осей)
- branch — new/list/get/return/exhaust (return из open/returned); budget — против потолка (<=18000)
- ceiling — мягкие потолки; intake — черновик источника, только чтение
- cost — record/stats; claim/release — захват/освобождение (лимит, след, аренда)
- guard — права по путям/intent (роль+владелец, задача из замка, github)
- task — new/status/get/list; ledger show; index/journal/birth/inbox — append+read/list (12 колонок)
- park — заморозка; report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ, причина<=10, exact+source)
- lever — приказы; publish/merge — гейт отчёта+фиксации+lint; токен в env, git rm --cached
- prior/card-get — прошлые карточки; precheck — на данных (AST-белый список)
- lint — «неполнота» (LaTeX/циклы/Самопроверка/INDEX.md); doctor/selftest --quiet; INDEX.md/CEILING.md регенерируются
- selftest — A–G+V+P+Q+R (165), --quiet, без сети; git<2.28 SKIP; %s

### Матрица прав ролей (из карточек)
Легенда: a2a/=qwr/bot/a2a/, fr/=fixrealm/, bot/=qwr/bot/; W0=fr/INDEX.tsv,fr/JOURNAL.md,a2a/inbox.jsonl; C0=a2a/births/*,a2a/locks/*; D0=bot/*,MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md.
| роль | write | create_only | deny |
|---|---|---|---|
| PLN | W0+a2a/ledger.tsv,fr/TERMS.md,fr/DEPEND.tsv,fr/BRANCH.tsv,a2a/ceiling.tsv | C0+a2a/tasks/*,fr/data/CASCADE-*,fr/data/CEIL-*,fr/data/COST-*,fr/data/PRECHECK-*,fr/data/INTAKE-* | D0+fr/cards/* |
| WRK | W0+a2a/tasks/{task}.tsv,fr/DEPEND.tsv,a2a/ceiling.tsv | C0+fr/cards/*,fr/data/* | D0+a2a/ledger.tsv |
| EUR | W0+a2a/tasks/{task}.tsv,fr/DEPEND.tsv,fr/BRANCH.tsv,a2a/ceiling.tsv | C0+fr/cards/*,fr/data/* | D0+a2a/ledger.tsv |
| CHK | W0+a2a/tasks/{task}.tsv,fr/DEPEND.tsv,a2a/ceiling.tsv | C0+fr/data/V*.md,fr/data/CASCADE-*,fr/data/PRECHECK-*,fr/data/COST-*,fr/data/CEIL-* | D0+a2a/ledger.tsv,fr/cards/* |
| LIT | W0+a2a/tasks/{task}.tsv,a2a/ceiling.tsv | C0+fr/data/L*.md,fr/data/INTAKE-*,fr/data/COST-*,fr/data/CEIL-* | D0+a2a/ledger.tsv,fr/cards/* |
| IDE | W0+fr/TERMS.md,a2a/tasks/{task}.tsv,fr/DEPEND.tsv,a2a/ceiling.tsv | C0+fr/cards/*,fr/data/* | D0+a2a/ledger.tsv |
| SYN | a2a/tasks/{task}.tsv,fr/JOURNAL.md,a2a/inbox.jsonl,a2a/ceiling.tsv | C0+fr/data/S*.md,fr/data/COST-*,fr/data/CEIL-* | D0+a2a/ledger.tsv,fr/cards/*,fr/INDEX.tsv |
| AUD | a2a/tasks/{task}.tsv,fr/JOURNAL.md,a2a/inbox.jsonl,fr/DEPEND.tsv,a2a/ceiling.tsv | C0+fr/data/AUD-*.md,fr/data/CASCADE-*,fr/data/COST-*,fr/data/CEIL-* | D0+a2a/ledger.tsv,fr/cards/* |
| EDT | bot/GATE.txt,bot/roles/*,bot/mod/*,bot/dict/*,bot/bin/*,MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md | C0 | fr/*,a2a/tasks/*,a2a/ledger.tsv |

### Глоссарий DSL↔русский (30)
| термин | русский |
|---|---|
| GOSUB / SUB | вызов подпрограммы / подпрограмма |
| RETURN | возврат; значение развилки |
| IF / THEN / ELSE | условие / тогда / иначе |
| GOTO / LABEL | переход / метка |
| NEXT | следующий кандидат развилки |
| DIM | объявление факта/бюджета |
| DENY | запрет действия |
| ASSERT | ограничение (счётчик цикла) |
| GATE | шлюз входа, файл старта |
| CARD | карточка роли: права, needs |
| needs / lazy | обязательные модули / по факту |
| slice | срез состояния |
| claim / release | захват / освобождение роли |
| guard | проверка прав до записи |
| intent | create / write / append |
| write / create_only / deny | запись / только создание / запрет |
| lever (РЫЧАГ) | приказ владельца, не задача |
| publish / merge | публикация / слияние в main |
| precheck | проверка на своих данных |
| lint | линт карточек и реестров |
| doctor | аудит поставки |
| selftest | золотые случаи на синтетике |
| flow | линт графа DSL |
| fork / FORK_ORDER | развилка / канон порядка |
| cascade / depend | каскад вердикта по основаниям |
| branch / park | ветка / заморозка без сдвига |
| ceiling | мягкий потолок, автоподнятие |
| intake | импорт источника черновиком |
| cost | факт расхода против оценки |
| trace (след) | append-only журнал задачи |

### Правила возврата результата (дословно)
1. Правь только файлы этой части. Пути не менять, файлы не удалять, не переименовывать.
2. Отдавай ТОЛЬКО изменённые файлы целиком, в тех же маркерах и оградах. Никаких «остальное без изменений», никаких многоточий, никаких диффов.
3. Файл, не влезающий в один ответ, отдавай фрагментами «ЧАСТЬ k/n» по границам def/class. Один ответ — не больше примерно 60000 байт кода.
4. Если часть после правок превысила 200000 Б — разрежь её на MONVOLk-1.md, MONVOLk-2.md и обнови паспорт и футер. Сквозную перенумерацию сделает инструмент при сборке.
5. Не поднимать жёсткие лимиты, не вшивать предметную математику в протокол, не перенумеровывать карточки, не удалять следы и рождения.
6. В конце — список правок: что, зачем, какой инвариант закрыт.

### Реестр дефектов (раздел C; статус на момент сборки)
- P0-1…P0-11 — qwr.py: ЗАКРЫТЫ этапом 2 (b28), блок 26; негативные 18/18.
- P1-12…P1-27 — qwr.py: ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16.
- P2-28…P2-36 — ЗАКРЫТЫ этапом 4 (b30): читатели/регенерация/«неполнота»/quiet/переиспользование/HANDBOOK; группа R, 4/4.
- P2-31 — закрыт блоком 25 (vol); недетерминизм 15.11 исправлен.
- Принадлежность дефекта части — по карте частей.

## Задание проверяющей нейросети

Сверяй документы с фактическим поведением инструмента (контракт в паспорте). Таблица приёмки не должна завышать: PASS только если проверка реально существует и проходит. Ссылок на несуществующие файлы быть не должно. Числа бюджетов и лимитов не менять, смысл протокола и инварианты G10 не менять. Пройдено: документы не противоречат коду, секретов нет, ограды и маркеры целы.
Дефекты этой части: P2-28, P2-29, P2-33, P2-35 (доки).

## Состав части

| файл | байт | sha256 | фрагмент |
|---|---|---|---|
| README.md | 18286 | bf816af02c13f5b479e39a99394732c56d1ebade4ac9a5e21bc9a54f39a218a8 | 1/1 |
| qwr/GUIDE.md | 36649 | 10f60320d78697d7da999f3bfff372c6171f92ac68ae68855d769a4a9b1cd55d | 1/1 |
| qwr/HANDBOOK.md | 21840 | 669aba8f6905dcb56756414ee7ddcc405fd2e6100f4cf4cd7b273c8d0d37b7ae | 1/1 |
| SELFTEST.md | 20135 | 89d3e8e78980338ddbf20b47147b03be46409fc22119dfa79e66e6218a0b2b89 | 1/1 |
| .gitignore | 218 | 5b7902cd481df3a256536aaf13e39f0af02b0c1176cda6e7411583c6af3c68a9 | 1/1 |

## Тела файлов

### Файл `README.md`
```text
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

## Verification

    python3 qwr/bot/bin/qwr.py doctor      # structure, budgets, flow, codes, manifest
    python3 qwr/bot/bin/qwr.py flow        # protocol graph lint (7 checks)
    python3 qwr/bot/bin/qwr.py selftest    # synthetic sandboxes, golden cases 8/11.7/12.7/17.12/19.5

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
git < 2.28; словарь только предметный %s. Негативные тесты `work/p1_negative.py`: 16/16 на новой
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


## Проверка

    python3 qwr/bot/bin/qwr.py doctor      # структура, бюджеты, flow, коды, манифест
    python3 qwr/bot/bin/qwr.py flow        # линт графа протокола (7 проверок)
    python3 qwr/bot/bin/qwr.py selftest    # синтетические песочницы, золотые 8/11.7/12.7/17.12/19.5

Все три должны завершиться OK. Соответствие приёмке — в SELFTEST.md.
```

### Файл `qwr/GUIDE.md`
```text
# GUIDE QWR v1.1 — подробное руководство

Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b26 и выше. Протокол
предметно-нейтрален: предметной математики в нём нет, предмет живёт в `fixrealm/`.
Машинный слой (`qwr/bot`) — английский телеграф с операторами; этот GUIDE — человеческий
слой, подробный русский. Монолит `QWR_v1.1_MONOLITH.md` — только для анализа.

## Что делать после Upload file

Владельцу — четыре строки:

1. Загрузи файлы корня поставки в целевой репозиторий (Upload file), сохрани пути.
2. Положи токен только в переменную окружения `QWR_TOKEN`, не в файлы и историю.
3. Убедись, что `fixrealm/` — пустой каркас; результаты агенты пишут туда сами по правам роли.
4. Дай агенту команду: «Читай GATE и выполняй resume».

Агент после загрузки читает `qwr/bot/GATE.txt` и выполняет `resume`. Больше на входе
ничего читать не нужно. `resume` идемпотентен: создаёт каркас, пересобирает манифест при
обновлении, проверяет целостность, выбирает роль по срезу и печатает `ДАЛЬШЕ: <роль>`.
Вопросов человеку в середине цикла нет; непонятное — в след со статусом `blk`.

## Карта поставки

    qwr/bot/GATE.txt          единственная точка входа (бюджет шлюза)
    qwr/bot/dict/subject.kv   точка адреса предметного словаря %s
    qwr/bot/roles/R.txt       карточка роли (CARD:BEGIN…CARD:END) и DSL-тело
    qwr/bot/mod/M.txt         модули: needs обязательные, lazy по факту
    qwr/bot/bin/qwr.py        инструмент, только stdlib
    qwr/bot/a2a/              tasks, births, locks, ledger.tsv, inbox.jsonl, park.tsv,
                              ceiling.tsv, sources.tsv, mandate.json, cache.json
    fixrealm/                 cards, data, INDEX.tsv, INDEX.md, TERMS.md, JOURNAL.md,
                              DEPEND.tsv, BRANCH.tsv
    MANIFEST.json             версия, хэши, оценки токенов, лимиты
    README.md, SELFTEST.md    человеческий слой
    qwr/HANDBOOK.md           руководство: 5 разделов инструкции + справочник (P2-35)
    qwr/quarantine/           карантин аномалий загрузки (не коммитится)

Протокол агенту только чтение; правка — роль EDT по рычагу владельца. `fixrealm` — в корне
репозитория; боты пишут результаты туда сами по правам роли; «только чтение» относится к
`qwr/bot`, не к `fixrealm`.

## Вход агента и измеренные бюджеты

Шаги входа: GATE всегда; MANIFEST — только версия и итог целостности; срез `slice` одним
вызовом; карточка `card --role R`; ролевой файл `roles/R.txt` только свой; модули `needs`
из карточки; `lazy` по факту; расшифровка встреченных кодов `dict load --codes`.

Лимиты (оценка токенов qwr-bytes/1, не счётчик платформы): шлюз 3000, карточка 800,
ролевой файл 2500, needs роли 6000, срез 1500, расшифровка 500, вход сессии 18000, цель 12000.
Превысил — сужай срез, не дочитывай. Запрещено: протокол целиком, GUIDE, чужие роли,
реестр целиком, словари целиком, обход каталогов.

Измеренные входы по ролям (doctor, оценка qwr-bytes/1):

    роль  шлюз  карточка  роль-файл  needs  срез  расшифровка  вход   цель 12000
    PLN   1714  240       544        3068   1500  500          7566   да
    WRK   1714  222       418        3068   1500  500          7422   да
    EUR   1714  230       398        3068   1500  500          7410   да
    CHK   1714  224       396        3068   1500  500          7402   да
    LIT   1714  219       381        2659   1500  500          6973   да
    IDE   1714  259       449        3068   1500  500          7490   да
    SYN   1714  244       395        2659   1500  500          7012   да
    AUD   1714  231       383        2659   1500  500          6987   да
    EDT   1714  178       313        1168   1500  500          5373   да

needs считается как максимум по ролям суммы ИХ needs, не сумма каталога mod. В b25 каталожная
сумма была 5998 и ломала поставку при добавлении модулей; в v1.1 максимум 3068, новые модули
lazy и не входят в needs. Шлюз сжат с 2971 до 1714 оценочных токенов.

## Развилка ролей

Канонический порядок (единственный источник — код `FORK_ORDER`, DSL `state.FORK` зеркалит):

    CHK  долг проверки > 0 и CHK свободен
    LIT  активный долг новизны > 0 и LIT свободен (анти-голод: уступает цикл, если LIT только что работал и есть ready)
    PLN  (ready_n = 0 и open_q > 0) или return_due > 0, и PLN свободен
    AUD  drift > 0 и AUD свободен
    EUR  return_due > 0 или (khi < 12 и open_q > 0), и EUR свободен
    WRK  ready_n > 0 и WRK свободен
    SYN  cards_n >= 8 и обзор не свежий, и SYN свободен
    IDE  idle и IDE свободен
    иначе ОТЧЁТ и выход, работу не выдумывать

`open_q` = карточки opn плюс задачи open/blk; ready-задачи принадлежат WRK, не EUR. Занятая роль —
следующий кандидат. PLN всегда один; CHK раньше WRK; одновременно не более трёх агентов.
idle = ready_n=0, open_q=0, debt_chk=0, agents=0, lit_active=0, return_due=0.

## Команды инструмента

Все команды — `python3 qwr/bot/bin/qwr.py <команда>`. Ниже основные.

    resume [--api local|github] [--by O]   единственная первая команда после GATE
    init                                   идемпотентный каркас, ничего не перезаписывает
    manifest [--check] [--build N]         пересборка/проверка манифеста, версия
    doctor [--measure] [--quiet]           структура, бюджеты, flow, коды, манифест
    flow                                   линт графа протокола (7 проверок)
    selftest [--quiet]                     синтетические песочницы и золотые случаи (167)
    slice [--api local|github]             срез состояния одним вызовом
    card --role R                          карточка роли
    need --role R [--lazy]                 список needs/lazy
    dict load --codes %s1,%s2              расшифровка встреченных кодов (бюджет 500)
    claim --role R --owner O [--task T] [--api]   атомарный захват
    release --role R --owner O [--task T] [--stale] [--api]
    guard --role R --owner O --paths P --intent create|write|append [--task T] [--content-file F]
    task new --id T --role PLN --owner O --block A0001-A0010 --cost 1e6 --artifact A --accept B --question Q [--card C] [--branch B]
    task status --id T --owner O --status S [--note N]
    task get --id T | task list            читатели без захвата (P2-30)
    ledger show                            реестр расхода по задачам (P2-30)
    index append --row R | index md | index check
    journal --text T --by O
    birth --owner O --role R [--task T] | birth list
    inbox --from F --to T --kind K --text X | inbox read
    park check | park set --branch B --reason R | park unset --branch B
    prior [--query Q] [--truth T] [--utility U] [--ground G] [--novelty N] [--show-ann]
    card-get --id A0001
    depend add --id C --base A,B --by O | depend list | depend get --id C
    cascade --id C --verdict ref|prf --by O [--reason R]
    branch new --point P [--card C] [--parent PP] --question Q [--status open|done|park|ref|ann] --by O
    branch list | branch get --point P | branch return --point P --angle A --by O | branch exhaust --point P --reason R
    budget --task T                        дефицит предметного бюджета со списком файлов
    ceiling show|set|auto|close|md         потолки (см. ниже)
    intake --source F [--repo R] [--section S] [--lines N]
    cost record --task T --ops N --sec N --tokens N --by O [--exact] | cost stats --branch B
    precheck --data F --predicate P [--etalon E] [--against C] [--id C] [--by O]
    lint                                   целостность реестра и карточек
    report --role R --owner O [--task T] [--result R] [--numbers N] [--shift S] [--state ЗЕЛЕНО|КРАСНО] [--verdict ...]
    lever --line "РЫЧАГ ..." [--source owner|auto] [--by O]
    publish [--state] [--verdict] [--api] | merge [--remote origin] [--api]
    upgrade [--by O] | unpack --file F | migrate | decompile --file F
    vol pack [--max-bytes N] [--target N] [--out D] | vol check --file F | vol join --dir D [--out O]
    vol renumber --dir D | vol diff --old D1 --new D2
    vol log --file F --ns «ИмяНС»         реестр частей: состояние + ТДВ для ручной вставки

## Потолки и автоподнятие (блок 17)

Жёсткие потолки никогда не поднимаются рычагом: лимиты накладных, память 512 МБ, выгрузка 5 МБ,
секунды 120, ops_hard_max 2e7, три агента, резерв блоков — HUMAN-ONLY, только EDT правкой протокола.
Мягкий предметный бюджет живёт в `a2a/ceiling.tsv` (по умолчанию 8000 токенов на ветку).

    ceiling show                           текущие потолки
    ceiling set --key K --value V --scope S --reason R --by O --source owner|auto
    ceiling auto --task T --trigger deficit --by O [--expected "выигрыш"]
    ceiling close --key K --spent N --shift yes|no --mult N --by O
    ceiling md                             генерирует CEILING.md

Автоподнятие: кратность x1 → x2 → x4, не более одного поднятия на этап, не более трёх на ветку
за 24 часа, жёсткий максимум 200000 − 20000. Отказ при: долге unc без вердикта LIT; дефиците без
списка файлов; серии из двух этапов без сдвига; ban ветки; прошлом поднятии без сдвига.
ops-авто только при вычисленной мощности и полноте, кратность не выше x2. Дефицит вычисляется
`budget --task T` со списком файлов-оснований. Факт расхода и сдвига записывается `ceiling close`;
открытое поднятие без «факт» не даёт следующего. Владелец может навсегда выключить автоподнятие
(ВЫКЛ соблюдается и в новой сессии). Подделка рычага владельцем агентом (source auto на HUMAN-ONLY)
отклоняется.

Форматы: `data/CEIL-n.tsv` (задача, было, стало, дефицит, файлы, триггер, ожидаемый выигрыш, ветка,
at, by, ver; строка «факт» с расходом, сдвигом и кратностью; открытое = без «факт»).
`data/COST-n.tsv` (ops_est/ops_fact/sec/tokens_est/tokens_fact/divergence/ветка/exact).
Систематическое расхождение оценка/факт больше 2x или меньше 0.5x — дефект планирования, запись AUD.

## Ветвление, допущения, каскад (блоки 2, 4, 8)

Опоры: `abs` безусловно, `cnd` условно. ground вычисляется: если любое основание cnd или не prf/def,
то ground = cnd. Запреты: cnd не может быть основанием abs; ann не лемма; глубина условной цепочки
не больше 3; открытых допущений не больше 5; доля cnd не больше 30% при 10 и более карточках;
допущение старше 5 этапов — просрочено.

    depend add --id C --base A,B --by O    вычисляет ground, отказ при превышении лимитов
    cascade --id C --verdict ref --by O    опровержение: зависимые получают ann, каскад до фикс-точки
    cascade --id C --verdict prf --by O    требует proof и закрытой CHK; истину не меняет, пересчитывает опоры

Каскад пишет `data/CASCADE-n.md` (русское заключение), строки INDEX обновляет, тела карточек не правит.
ann не равно ref: ann — аннулировано (потеряло основание), ref — опровергнуто контрпримером.

Ветвление: `BRANCH.tsv` (point, card, question, parent, depth, branches_tried, status, next_angles, at).
Глубина не больше 4 (B1=1 … D2=4, D3=5 отказ). Возвратов не больше 3. Возврат только при закрытых
детях и с новым углом атаки; без нового угла отказ. Исчерпание — park ветки с запиской.
return_due — открытые точки, у которых все дети done/park/ref/ann. Разморозка — человеком рычагом
или EUR с другим углом. Три этапа без сдвига — park.

## Фиксация и две оси (блоки 6, 7)

Каждый этап, включая провал: карточка `cards/A<номер>.md`, артефакт `data`, строка JOURNAL,
обновление INDEX. Отрицательный результат наравне с положительным. Две оси раздельно:
истина def prf emp hyp opn ref ann; новизна cls knw nfd unc. emp → prf только письменное
доказательство плюс закрытая задача CHK другим агентом; prf → ref только явный контрпример;
knw требует ссылки; nfd требует двух названных источников с датой проверки, иначе unc;
nfd не означает ново. Эврика статус не повышает.

Карточка: формулировка одной фразой, обе оси, метод, доказательство или тест, рецепт
воспроизведения с параметрами и версией, связи, польза (latent допустим с причиной), раздел
Самопроверка. Markdown заказчика: без LaTeX; формулы без индексов — блоком с отступом четыре
пробела; формулы с индексами — строкой с Unicode-индексами, например a₁ + b² = c; заголовки
не глубже третьего уровня. Word/docx в fixrealm запрещён.

Номера: один номер — одно утверждение навсегда; выдаёт PLN блоками; не переиспользуются,
не перенумеровываются, дыры сохраняются; блок A9001–A9099 зарезервирован за самотестом.
INDEX.tsv — машинная истина, INDEX.md генерируется инструментом. Общие файлы — дозапись:
прочитать, дописать, обратное чтение; конфликт — перечитать, повторить до трёх раз.

Перед публикацией новой формулы или обобщения — `precheck` на сохранённых data и `lint`.
precheck с `--etalon` сначала гоняет предикат на эталоне: расхождение на эталоне отказывает
публикацию независимо от чистоты своих данных. precheck с `--against C` гоняет предикат на data
доказанной карточки C: нарушение — КОНФЛИКТ, новый результат получает ref и запускается каскад.

## Импорт и миграция наследия (блоки 15, 24)

    intake --source F [--repo R]           черновик INTAKE-n.tsv, источник только чтение

Источник регистрируется в `a2a/sources.tsv` (path, sha, at) и становится только чтение для всех
ролей, с захватом или без. Повторный импорт того же sha — IDEMPOTENT. Таблицы источника — в
отдельный эталон TSV; код — «исполнялся: нет». Лемма источника импортируется как emp, не prf.
Формулы нормализуются, вид определяется (def/lemma/counterexample/open/table/code/link).

Миграция наследия `migrate` — только добавительная: `%s` расшифровывается, добавляется опора abs,
Допущения, провенанс-наследие. Неизвестные коды и дубли — задачи PLN. Удаление карточек, следов,
рождений и перенумерация запрещены. Рецепты миграции для типичных наследий:

A0107 (старая карточка с кодом %s и без опоры): migrate расшифровывает %s из TERMS, добавляет
«опора: abs», раздел Допущения, провенанс «наследие repo/path@sha». Истина и новизна не меняются.

A0109 (старая карточка с LaTeX или Word): migrate не переписывает тело; создаёт задачу PLN на
ручную правку формата (Markdown без LaTeX, формулы с отступом или Unicode-индексы), потому что
автоматическая правка формулы рискованна. Word/docx помечается дефектом lint.

## Публикация и стоп (блоки 9, 13)

Условие пуша: ЗЕЛЕНО и ПУБЛИКОВАТЬ, этап зафиксирован, манифест OK, гейт check пройден
(precheck и lint), есть квоты и инструменты. Условие выполнено — пуш обязателен. Публикуй
владельца или РЫЧАГ ПУБЛИКУЙ запускает `publish`: git add, commit, push в main без force.
СТОП после пуша: успешный пуш завершает сообщение — отчёт и выход; новые вычисления в том же
сообщении запрещены. Нет квоты или инструмента — фиксация, pending в следе, НЕ ПУБЛИКОВАТЬ
с причиной, выход. Красное не пушить никогда. Слияние прямо в main: merge пушит HEAD:main,
отклонение — pull --rebase, повтор до трёх раз, конфликт — НЕ ПУБЛИКОВАТЬ. Ветки и PR не создавать.

Отчёт — не более 30 строк: роль и владелец, задача, результат, новые номера, сдвиг, расход токенов,
композитная версия. Расход обязателен всегда; оценка помечается словом «оценка», выдавать её за
точный расход запрещено. Последние две строки строго:

    СОСТОЯНИЕ: ЗЕЛЕНО|КРАСНО
    ВЕРДИКТ: ПУБЛИКОВАТЬ|НЕ ПУБЛИКОВАТЬ — причина не более 10 слов

## Рычаги владельца (блок 14)

Рычаг — отдельная строка со слова РЫЧАГ, исполняется только он; без РЫЧАГ это описание задачи.
Рычаг перекрывает развилку; исполняет конкретная роль, без прав guard отклонит.

    РЫЧАГ ОТЧЁТ | СТАТУС | ОБЗОР           срез состояния, только чтение
    РЫЧАГ РАЗМОРОЗЬ <ветка>                PLN, снять park при новом угле
    РЫЧАГ ПОТОЛОК [N]                      PLN, показать или изменить потолок операций
    РЫЧАГ ПРОТОКОЛ <правка>                EDT, HUMAN-ONLY, правка и пересборка манифеста
    РЫЧАГ СЛОВАРЬ                          PLN, предметный словарь TERMS
    РЫЧАГ ПУБЛИКУЙ                         пуш зелёного этапа и стоп
    РЫЧАГ РАСЧИСТИ                         снять брошенные замки с записью; живые чужие не трогать

HUMAN-ONLY: правка протокола, снятие чужого живого замка, изменение зарезервированных блоков,
жёсткие потолки — только человеком через рычаг. Рычаг исполняется один раз; повтор без нового
сообщения не исполнять. «Продолжай» без РЫЧАГ — возобновление своего этапа с последней фиксации.

## Обновление поставки (блоки 1, 21)

`upgrade` перечисляет аномалии до перемещения: GATE/bot в корне → канонический путь; суффиксы « 2»/«(1)»
→ карантин; MONOLITH/MONVOL и файлы вне EXPECTED_FILES → `qwr/quarantine/`. .gitignore пополняется
шаблонами анализа, карантином и __pycache__. mandate.json kind=update; манифест пересобирается;
строка JOURNAL. При провале бюджетов rc1. `unpack --file F` разворачивает монолит в поставку по
маркерам «Файл `путь`»; монолит в живой репозиторий не грузится. Идемпотентность: init/upgrade
ничего не перезаписывают, существующее сохраняется.

## Части монолита для внешнего анализа (блок 25)

Монолит целиком в нейросеть не отправляется: он режется на самодостаточные части
`QWR_v1.1_MONVOL1.md`, `MONVOL2.md`, ... (без ведущих нулей). Цель части 150000 Б, жёсткий
предел 200000 Б UTF-8. Рез — только по границам файлов; файл больше цели режется на фрагменты
по границам def/class/баннеров «# ----------», никогда внутри функции или строки. Каждый
python-фрагмент проходит ast.parse отдельно; фрагменты склеиваются ровно одним \n, хвост
файла — один \n. Состав части: шапка, одинаковый паспорт (8–12 кБ: цель, карта частей,
LIMITS/CEILINGS, G10, оси/роли/FORK_ORDER, контракт инструмента, матрица прав, глоссарий 30,
правила возврата, реестр дефектов), задание, таблица состава (файл/байт/sha256/фрагмент),
тела в оградах (python для .py, text для остального), json-футер с sha256 целых файлов.

Рабочий цикл владельца:

1. `vol pack --out parts` — собрать части из поставки (печать размеров и sha256 частей).
2. Отправить в проверяющую нейросеть ОДНУ часть. Она правит только файлы этой части и
   возвращает изменённые файлы целиком в тех же маркерах/оградах (правила возврата — в паспорте).
3. Принести изменённые части обратно; `vol check --file F` проверяет паспорт, футер, маркеры,
   размеры, sha256 тел, непрерывность фрагментов, ast.parse, отсутствие секретов.
4. Если нейросеть разрезала часть выше 200000 Б на MONVOLk-1.md/MONVOLk-2.md — `vol renumber --dir D`
   делает сквозную нумерацию и чинит шапки/футеры/prev/next.
5. `vol join --dir D --out rebuilt` — собрать поставку; sha256 каждого файла сверяется с футером,
   при любом расхождении отказ с именем файла. `vol diff --old D1 --new D2` — список изменённых файлов.

Части — артефакты анализа: `.gitignore` содержит `*MONVOL*.md`, ANALYSIS_PATTERNS тоже,
`upgrade` карантинит MONVOL так же, как MONOLITH. `unpack` остаётся совместимым со старым
монолитом без фрагментов. Золотые случаи блока 25 — группа V selftest.

## Гейты P0 (блок 26)

Публикация и слияние идут через один гейт `_publish_gate`: состояние и вердикт берутся
из зафиксированного отчёта (`report` пишет `a2a/last_report.json`), этап должен быть
зафиксирован (карточка/вердикт, data, JOURNAL, INDEX), у публикуемых prf/emp-карточек с
data обязателен раздел Самопроверка (precheck-фиксация), lint должен пройти. В local-режиме
пуш не выполняется и PUSH OK не печатается; рычаг ПУБЛИКУЙ читает реальное состояние, а не
форсит ЗЕЛЕНО. Команды записи (depend/cascade/ceiling/branch/intake/cost/task/index/journal/
inbox) требуют --role/--owner и живой захват; guard берёт задачу из замка, а не из CLI.
Матрица прав в карточках покрыла DEPEND/BRANCH/ceiling/sources/CASCADE/CEIL/COST/PRECHECK/
INTAKE; cascade создаёт заключение с intent=create. claim считает все живые замки против
agents_max (task-замок не обходит лимит). prf требует письменного доказательства и закрытой
CHK другим агентом (data/V<n>.md, владелец ≠ автор, непустое тело); ref — артефакта-
контрпримера; index append гейтит переходы истины (emp→prf, prf→ref). precheck исполняет
предикат AST-интерпретатором с белым списком операций вместо eval. Золотые случаи блока 26 —
группа P selftest (негативные, обязаны падать на b27).
## Исправления P1 (блок 27)

Этап 3 (b29) закрыл P1-12…P1-27. Кэш дрейфа (`_index_sig`) включает размеры и mtime_ns
тел карточек, а не только INDEX.tsv. `slice.ready` фильтрует задачи замороженных веток.
`lint` безопасно читает колонку data (короткая строка INDEX не роняет IndexError) и добавляет
проверки: LaTeX (`$...$`, `\(`, `\frac`…), заголовки глубже 3, индексные формулы (`_{`/`^{`),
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


## Проверка и приёмка

    doctor      структура, бюджеты по ролям, flow, неизвестные коды, манифест
    flow        7 проверок графа: GOSUB→SUB с RETURN; достижимость меток; канон развилки;
                needs == GOSUB − lazy; guard/check/push на каждом пути записи; цикл со счётчиком;
                числа лимитов не дублируются в DSL
    selftest    синтетические песочницы из EXPECTED_FILES; группы A–G+P+Q+R+S+V (167); золотые 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27

Подробное соответствие приёмке ТЗ — в SELFTEST.md. Все три команды должны завершиться OK.
```

### Файл `qwr/HANDBOOK.md`
```text
# QWR v1.1 — РУКОВОДСТВО (HANDBOOK)

Человеческий файл. Не входит во вход агента (18000 Б) и в предметный бюджет.
Инструкция из пяти разделов + справочник (модель угроз, ADR, схемы, сквозной пример,
troubleshooting, метрики, определения). Источник истины о протоколе — монолит;
этот файл объясняет, как им пользоваться, не подменяя его.

---

## РАЗДЕЛ 1. Как пользоваться протоколом

Протокол QWR координирует работу агентов над общей базой знаний `fixrealm/`.
Каждый агент действует в роли, владеет замком, тратит бюджет и оставляет след.

**Запуск иbootstrap.**
1. `python3 qwr/bot/bin/qwr.py init` — создать скелет (идемпотентно).
2. `python3 qwr/bot/bin/qwr.py doctor` — проверить структуру, бюджеты, манифест.
   Агенту: `doctor --quiet` (только вердикт, без построчного вывода — экономия входа).
3. `python3 qwr/bot/bin/qwr.py manifest --build N` — зафиксировать сборку.

**Роли (9).** PLN план, WRK исполнение, EUR гипотезы, CHK проверка, LIT литература,
IDE посев, SYN обзор, AUD аудит дрейфа, EDT правка протокола. Порядок захвата при
конкуренции — FORK_ORDER: CHK, LIT, PLN, AUD, EUR, WRK, SYN, IDE.

**Цикл агента (см. определения в справочнике).**
1. `birth --owner <id> --role <R>` — рождение (запись в BIRTHS.tsv, не удалять).
2. `claim --role <R> --owner <id>` — захват замка (локальный JSON или github API).
   Замок живёт 60 мин; продлевается следом/арендой. Брошенный снимается с эпоха+1.
3. `need` / `slice` — что нужно и какой срез работы (≤1500 Б). `slice` фильтрует
   припаркованное, считает долги проверки/новизны, открытые вопросы.
4. `task new --id T.. --role R --owner .. --block A..-A.. --cost .. --artifact ..
   --accept .. --question .. --branch B..` — задача с потолком операций.
5. Работа с карточками: `card`, `index append` (12 колонок), `depend add`,
   `cascade ref|prf`, `branch new|return|exhaust`. Истина и новизна ортогональны.
6. `guard --role R --paths .. --intent write` — проверка прав ДО записи.
   write/create_only/deny по матрице роли. Источник sources.tsv — deny для всех.
7. `report --state .. --verdict .. --reason ..` — отчёт (reason ≤10 слов).
   `report --exact` требует `--source`. Вердикт ЗЕЛЕНО/ПУБЛИКОВАТЬ для публикации.
8. `release --role R --owner ..` — освобождение замка.
9. `publish` / `merge` — только через гейт (штамп версии, провенанс, JOURNAL,
   data-артефакт, INDEX-строка, last_report). Токен — через GIT_CONFIG_COUNT, не в файлах.

**Бюджеты (никогда не поднимаются).** шлюз 3000, карточка 800, роль 2500, needs 6000,
срез 1500, расшифровка 500, вход 18000 Б. Кириллица 4.4 Б/ток, прочее 3.6.
Права ролей пополняются в карточках — следить за лимитом карточки 800 Б.

**Чтение без захвата.** `prior --query`, `card-get --id`, `task list|get`,
`ledger show`, `birth list`, `branch get|list`, `depend get|list`, `inbox read` —
читатели, не требующие замка. Используй их для переиспользования чужого результата.

**Реестр частей.** После проверки любой части MONVOL нейросеть (НС) даёт владельцу ТДВ —
текст для вставки в ручной реестр частей. Инструмент формирует ТДВ: `vol log --file F --ns «ИмяНС»`
(подробнее — справочник «Реестр частей монолита»).

---

## РАЗДЕЛ 2. Как улучшать, исправлять и дополнять протокол

Протокол правит **только роль EDT по рычагу владельца** (HUMAN-ONLY). Агент не
подделывает рычаг. Порядок:

1. Владелец выдаёт рычаг: `lever` (kind=update — узкий мандат: MANIFEST + скелет;
   kind=edit — полная правка протокола). Без рычага EDT не правит (`guard` откажет).
2. Захватить EDT, внести правки в файлы протокола (модули `qwr/bot/mod/*.txt`,
   роли `roles/*.txt`, GATE.txt, код `bin/qwr.py`).
3. **Не поднимать лимиты**, не вшивать предметную математику, не перенумеровывать
   карточки, не удалять следы и рождения. Инварианты G10 соблюдать.
4. Пересобрать манифест: `manifest --build N+1` (явный --build фиксирует номер;
   без --build сборка растёт сама). Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1_bN`
   попадает в каждый артефакт.
5. Прогнать `doctor`, `flow`, `selftest` — все зелёные. На каждый P0/P1 — негативный
   тест, падающий на старом коде (work/p0_negative.py, p1_negative.py, p2_negative.py).
6. Пересобрать части: `vol pack --out ..`, `vol check --file ..`, `vol join --dir ..`
   (побайтно). Части MONVOL — только для анализа, не коммитятся (в .gitignore).
7. Обновить README/SELFTEST/GUIDE/HANDBOOK под изменения.

**Дисциплина правок кода.** Править скриптом с `assert count==1` + `ast.parse`,
проверять grep'ом (edit_file ненадёжен для кода). Якоря брать дословно из файла.
Один top-level def нельзя разрезать; большие функции выносить в отдельные def.

**Дисциплина поставки.** Поставка — только модульные файлы QWR_v1.1/ (корневые пути).
Монолит и части — не поставка. После этапа: doctor/flow/selftest зелёные, манифест
пересобран, сборка повышена, части пересобраны, обратимость проверена, runtime вычищен,
оба zip (поставка + части) с testzip OK. Недоделку не выдавать.

---

## РАЗДЕЛ 3. Как искать ошибки в протоколе

Слои проверки (от дешёвого к дорогому):
- `doctor` — структура, бюджеты, манифест, осиротевшие файлы протокола.
- `flow` — граф модулей: каждый GOSUB имеет SUB/RETURN, метки достижимы, fork,
  needs, циклы, числа (7 проверок).
- `lint` — полнота карточек: «неполнота» (карточка без INDEX, data не существует,
  emp/prf без data и доказательства, карточка не существует), LaTeX, `^#{4,}`,
  `[_^]\{`, протухший INDEX.md, циклы DEPEND, склеенные пути.
- `selftest` — 165 проверок, группы A–G + P(P0) + Q(P1) + R(P2) + V(vol).
  Агенту: `selftest --quiet` (только tally). Вывод doctor/selftest — инструмент
  EDT/владельца, во вход 18000 Б не входит.
- `manifest` — sha256 всех файлов; `vol check`/`vol join` — целостность частей.
- Негативные тесты work/p*_negative.py против baseline — доказательство, что дефект
  закрыт (PASS на новом, FAIL на старом).

**Оси истины/новизны.** truth: def, prf, emp, hyp, opn, ref, ann. novelty: cls, knw,
nfd, unc. Ошибка = несоответствие оси (hyp выдан за prf без доказательства; emp без
data; def в долге новизны). `depend` ground: def/prf → строгая опора, иначе cnd.

**Дрейф.** AUD ищет расхождение замеров, устаревшие опоры, припаркованное.
`_compute_drift_awaiting` — карточки, ждущие CHK. Реестр дефектов по ID (P0/P1/P2) —
в SELFTEST.md и отчётах этапов.

**Типичные ложные падения selftest.** Многострочный detail в `ck(..., detail=out)`
вставляет строки `FAIL\t…` в лог → ложные падения при grep. Деталь однострочная.
Исключение внутри cmd_selftest обрывает прогон → isdir-guards в группе V.

---

## РАЗДЕЛ 4. Для каких целей создан протокол

QWR создан, чтобы **несколько ИИ-агентов могли совместно накапливать проверяемое
знание** без хаоса: каждый результат имеет провенанс (кто, когда, на какой опоре),
ось истины (def/prf/emp/hyp/opn/ref/ann) и ось новизны (cls/knw/nfd/unc), бюджет
операций и след в журнале. Протокол гарантирует:
- обратимость и аудируемость (следы и рождения не удаляются, карточки не перенумеровываются);
- дисциплину ресурсов (фиксированные бюджеты, потолки операций, замки с арендой);
- офлайн-первичность (локальные JSON-замки; github API — опция);
- разделение знания и инструмента (протокол не содержит предметной математики);
- безопасную правку самого протокола (только EDT по рычагу, гейт публикации);
- анализируемость большими моделями (части MONVOL с паспортом и футером, резка по
  границам файлов/def, побайтная обратимость).

Это не база данных общего назначения и не решатель предметных задач. Это дисциплина
совместной работы над знаниями с доказуемой целостностью.

---

## РАЗДЕЛ 5. Для каких целей применим протокол

Применим там, где нужны **провенанс + проверка + бюджет + многоагентность**:
- исследовательские базы знаний (накопление фактов/гипотез/доказательств с опорами);
- совместная работа агентов над общей предметной областью без потери следов;
- аудит и версионирование утверждений (истина/новизна, дрейф, каскады ref/prf);
- рецензирование больших корпусов LLM (части MONVOL, паспорт, правила возврата);
- проекты с жёсткой дисциплиной ресурсов и обратимостью.

Не применим / не предназначен:
- как решатель предметной математики (математика не вшивается в протокол);
- как хранилище произвольных данных без осей истины/новизны;
- для подъёма лимитов ради удобства (лимиты фиксированы, правка только EDT);
- как замена git/CI (публикация через гейт, но протокол не управляет ветками/PR).

---

# СПРАВОЧНИК (P2-35)

## Модель угроз
| Угроза | Механизм защиты |
|---|---|
| Утечка токена | токен через GIT_CONFIG_COUNT, не в файлах/истории; release github 404→ok |
| Force-push в main / пуш красного | гейт publish/merge: вердикт ЗЕЛЕНО, штамп версии, провенанс |
| Правка протокола не-EDT | guard: EDT без рычага отказ; узкий мандат kind=update |
| Подделка рычага агентом | HUMAN-ONLY (lever), guard отказ |
| Захват брошенного замка | эпоха+1, fresh_trace, аренда 60 мин |
| Дрейф / устаревшие опоры | AUD, depend ground, cascade, lint циклов |
| Фабрикация (hyp→prf без proof) | оси истины/новизны, lint неполноты, гейт data-артефакта |
| Переполнение бюджета | фиксированные LIMITS, ceiling ops, subject_budget capped input |
| Коммит MONVOL/монолита | .gitignore `*MONVOL*.md`, upgrade карантинит |
| Порча частей | vol check sha256, join побайтно, отказ при изменённом байте/пропуске |

## ADR (ключевые решения)
- **Офлайн-первичность.** Локальные JSON-замки по умолчанию; github API — опция
  (--api). Причина: работа без сети и токена.
- **Композитная версия.** `QWR:ALV-1.1_PPV-1.1_TAV-1.1_bN` в каждом артефакте.
  Причина: сквозная прослеживаемость сборки.
- **Части MONVOL для LLM.** Резка по границам файлов/def, паспорт 8–12 кБ, футер
  sha256, цель 150000/предел 200000 Б. Причина: поштучный анализ большой моделью.
- **Оси истины/новизны ортогональны.** truth × novelty. Причина: отделить «что это»
  от «насколько ново».
- **Бюджеты фиксированы, правка только EDT.** Причина: дисциплина ресурсов не
  размывается удобством.
- **Протокол без предметной математики.** Причина: разделение знания и инструмента.

## Схемы TSV / JSON
- **INDEX.tsv (12 колонок):** id, truth, novelty, title, method, card, data, bases,
  utility, ver, at, owner.
- **DEPEND.tsv:** id, base, ground (def/prf→строгая, иначе cnd), at, by.
- **BRANCH.tsv:** point, question, state (open/returned/exhausted), returns, by, at.
- **LEDGER.tsv:** task, role, owner, block, cost_ops, mem_mb, artifact, status, ver, at.
- **CEILING.tsv / CEIL-факты:** key, value, at, by; факты CEIL-n.
- **tasks/T..json:** id, role, owner, block, cost_ops, mem_mb, ceiling_ops, artifact,
  accept, question, branch, ver, at.
- **locks/R.json:** role, owner, task, born_at, epoch, ver.
- **BIRTHS.tsv:** owner, role, task, at. **inbox.jsonl:** from, to, kind, text, at.

## Сквозной пример

    init; doctor --quiet; manifest --build 30
    birth --owner a1 --role WRK
    claim --role WRK --owner a1
    need; slice                      # срез ≤1500 Б
    task new --id T1 --role WRK --owner a1 --block A100-A110 --cost 1e6 \
             --artifact out.tsv --accept "сходится" --question "почему?" --branch B1
    card ...; index append --row "A100\temp\tknw\t...\t..."   # 12 колонок
    depend add --id A101 --base A100 --by a1 --role WRK --owner a1
    guard --role WRK --paths fixrealm/cards/A100.md --intent write   # 0 можно
    report --state done --verdict ЗЕЛЕНО --reason "проверено"
    cascade prf ...; index md
    release --role WRK --owner a1
    publish                          # через гейт

## Troubleshooting
| Симптом | Причина / лечение |
|---|---|
| `422 занято` | замок жив (аренда/след); дождаться или снять брошенный (эпоха+1) |
| `1 EDT без рычага` | нужен lever владельца; захватить EDT |
| `ОТКАЗ: дефицит без списка файлов` | task_closure пуст — нет карточек блока |
| `НЕИЗВЕСТНЫЙ КОД` (dict) | код не в TERMS.md; load_dicts только TERMS.md |
| JOIN ОТКАЗ | изменённый байт/пропущенный фрагмент/часть >200000; пересобрать pack |
| lint «неполнота» | карточка без INDEX/data/proof; дополнить, не переименовывать в «сироту» |
| selftest обрывается | исключение в группе; isdir-guard; однострочный detail |
| бюджет паспорта >12000 | много частей (~43 Б/часть); проверить мелкую резку |

## Метрики (slice)
- **khi** — коэффициент здоровья/готовности.
- **debt_chk** — долг проверки (открытые check/verify задачи + awaiting_chk).
- **debt_lit** — долг новизны (unc, кроме def и резерва A9001-A9099): active+latent+other.
- **open_q** — открытые вопросы (opn карточки + open/blk задачи).
- **idle** — нет ready, open_q, debt_chk, живых замков.
- **ready_n** — готовые задачи (WRK).

## Определения: этап / задача / цикл
- **Этап (stage)** — стадия развития протокола (этап 1 vol, этап 2 P0, этап 3 P1,
  этап 4 P2+доки). Завершается зелёными doctor/flow/selftest, новой сборкой, частями.
- **Задача (task, T-id)** — единица работы: блок карточек, потолок операций, артефакт,
  критерий приёмки, вопрос, ветка. Живёт в tasks/T..json + LEDGER.
- **Цикл (agent loop)** — need → slice → task → работа → guard → report → release.
  Повторяется, пока есть долг/вопросы; idle завершает.

## Реестр частей монолита (этап 5)
Ручной реестр владельца (напр. `REESTR_MONVOL.md`, в поставку не входит). После проверки
части НС даёт **ТДВ** — готовую строку с 6 полями: номер, дата создания, дата последней
проверки, количество проведённых проверок, дата последнего изменения, чем проверялось (НС);
плюс sha256. Команда:

    python3 qwr/bot/bin/qwr.py vol log --file QWR_v1.1_MONVOLk.md --ns "ИмяНС"

`vol log` проверяет целостность (`_vol_verify`), ведёт состояние в sidecar
`qwr/bot/a2a/vol_registry.json`: счётчик проверок накопительный; дата создания — mtime части
при первой регистрации номера; дата последнего изменения — при смене sha256; дата последней
проверки и НС — текущие. Печатает строку ТДВ; владелец вручную вставляет/заменяет строку части
в реестре-md. Инструмент реестр-md не пишет — ведение остаётся ручным. При отказе целостности
vol log возвращает 1, но запись формирует (с комментариями о дефектах).

## root reset (перенос/сброс корня)
- Корень задаётся `QWR_ROOT` (env) или `--root ROOT`. Все пути относительны корня.
- Перенос: скопировать QWR_v1.1/ в новый корень, `init` (идемпотентно), `doctor`,
  `manifest --build N`. fixrealm/ сохраняется (следы/рождения не удалять).
- Сброс песочницы: удалить fixrealm/, qwr/bot/a2a/, qwr/quarantine/, __pycache__;
  `init` пересоздаёт скелет. Протокольные файлы не трогать.
- vol pack/check/join разрешают пути относительно корня поставки: запускать из
  QWR_v1.1 с `--file ../MONVOLi.md`, `--dir ..`, `--out ../work/…`.
```

### Файл `SELFTEST.md`
```text
# SELFTEST QWR v1.1 — соответствие приёмке ТЗ

Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b30. Прогон синтетический:
песочницы собираются из EXPECTED_FILES, живой репозиторий не трогается. Git отсутствует или
старше 2.28 — SKIP c причиной для merge/secret/monolith/unborn; в этой среде git 2.39, SKIP нет.

## Как запустить

    python3 qwr/bot/bin/qwr.py doctor      # структура, бюджеты, flow, коды, манифест -> DOCTOR OK
    python3 qwr/bot/bin/qwr.py flow        # линт графа протокола, 7 проверок -> FLOW OK
    python3 qwr/bot/bin/qwr.py selftest    # группы A-G+P+Q+R+S+V -> SELFTEST OK
    # блок 19/6.5 покрыт группой F selftest (mock GitHub API); work/test19.py в поставку не входит

Вложенные прогоны selftest идут с `QWR_NO_SELFTEST=1`, чтобы resume не зацикливался.

## Итог прогона

    SELFTEST OK: 167 PASS, 0 FAIL, 0 SKIP
    DOCTOR OK, FLOW OK (7/7); блок 19 — группа F selftest (work/test19.py вне поставки)
    Золотые случаи ТЗ: блоки 8, 11.7, 12.7, 17.12, 19.5, 25, 26, 27 — все PASS
    P2 (этап 4): группа R — читатели, регенерация, «неполнота», quiet, переиспользование,
    честные golden блоков 0/20/21/6/17.12 (P2-29). Этап 5: группа S — реестр частей (vol log),
    учёт токенов. Негативные work/p2_negative.py: 4/4 на b30, 0/4 на b29.

## Соответствие приёмке ТЗ

Таблица: требование ТЗ -> проверка selftest -> статус.

    Блок  Требование                                              Проверка                                            Статус
    0     Word/docx запрещён, Markdown без LaTeX                  Q P1-16 LaTeX; R P2-33 lint «неполнота»            PASS
    1     resume — единственная первая команда, без вопроса       8.1 свежий репозиторий; 8.2 имитация Upload file     PASS
    1     CORRUPT: отчёт и выход, не обновление                   1.1 CORRUPT                                          PASS
    1     unpack монолита в поставку                              8.3 загружен только монолит                          PASS
    2     две оси раздельно, переходы по основанию                A lint полной карточки; 8.6 dependents abs           PASS
    2     каскад ref: ann у зависимых, CASCADE                    8.4 каскад ref                                       PASS
    2     противоречие с доказанной: ref + каскад                 8.5 противоречие с доказанной                        PASS
    3     развилка по срезу, канонический порядок                 12.7 девять состояний + занятая роль                 PASS
    4     ветвление: глубина, возвраты, новый угол                8.8 возвраты и лимит глубины                         PASS
    5     предметный словарь %s в TERMS, не в протоколе           A расшифровка %s; слой %c убран                      PASS
    6     guard: права роли, чужой след запрещён                  6.1 guard чужой след; 8.10 WRK свой след             PASS
    6     захват атомарный, брошенный с эпоха+1                   A захват 201/422; 19.5 github; R P2-29 локальный             PASS
    6     park идемпотентен                                       6.8 park check идемпотентен                          PASS
    7     фиксация этапа, INDEX.md генерируется                   A INDEX.md гиперссылки/колонка опора                 PASS
    8     золотые случаи блока 8                                  8.1-8.11 (см. ниже)                                  PASS
    9     отчёт <= 30 строк, расход, две последние строки         A отчёт<=30, расход, АВТОПОТОЛОК                     PASS
    9     красное не пушится, зелёное пушится и СТОП              A красное/не публиковать/зелёное+СТОП                PASS
    10    запреты: не вшивать математику, не повышать лимиты      flow потолки не дублируются; doctor бюджеты          PASS
    11    посев: параметр, эталон, пол, приз, смена предмета      11.7 посев без параметра/эталона/свой прогон         PASS
    11    большой перебор до вердикта LIT запрещён                11.7 пол долг LIT                                    PASS
    11    precheck: эталон важнее чистых своих данных             11.7 precheck расхождение с эталоном                 PASS
    12    машинный слой DSL, граф без спагетти                    12.4 flow графа OK (7 проверок)                      PASS
    12    decompile: русский вид машинного файла                  12.3 decompile русский вид                           PASS
    12    отсутствие модуля: blk и выход, не догадки              12.7 отсутствие модуля                               PASS
    13    слияние в main без force, секрет блокирует пуш          A слияние fast-forward; 8.11 секрет в диффе          PASS
    14    рычаг — приказ, без РЫЧАГ не приказ                     A рычаг статус; A без РЫЧАГ не приказ                PASS
    14    рычаг ПУБЛИКУЙ                                          A рычаг ПУБЛИКУЙ                                     PASS
    15    intake: черновик, лемма emp не prf, источник чтение     15.11 intake черновик; 15.5 источник только чтение   PASS
    15    повторный импорт того же sha идемпотентен               15.5 повторный импорт IDEMPOTENT                     PASS
    17    дефицит со списком файлов, автоподнятие x1->x2          17.12 дефицит; 17.12 поднятие x1->x2                 PASS
    17    одно поднятие на этап, жёсткий потолок не поднять       17.12 второе поднятие; 17.12 жёсткий потолок         PASS
    17    auto на HUMAN-ONLY отклонён, ВЫКЛ в новой сессии        17.12 auto-источник; 17.12 ВЫКЛ                      PASS
    17    серия без сдвига: поднятие отклонено, факт записан      17.12 серия без сдвига; 17.9 факт                    PASS
    17    CEILING.md генерируется                                 17.10 CEILING.md                                     PASS
    19    github захват/освобождение, зеркало, лимит трёх         19.5 github 201/422/DELETE+sha/эпоха/лимит           PASS
    20    triage долга: def и резерв исключены                    R P2-29 def/резерв исключены; A срез                         PASS
    21    идемпотентный init, узкий мандат EDT                    R P2-29 EDT без рычага/init×2; A doctor               PASS
    22    needs max по ролям, кэш дрейфа                          doctor needs max; 22.2 кэш дрейфа                    PASS
    22    prior фильтры, ann скрыт без --show-ann                 22.4 prior фильтры; 22.4 --show-ann                  PASS
    22    монолит не коммитится                                   22.5 монолит не коммитится (.gitignore)              PASS
    23    COST факт с расхождением, статистика калибровки         23.1 COST факт; 23.2 статистика                      PASS
    24    миграция наследия добавительная                         24.5 миграция %s расшифрован, опора добавлена        PASS
    25    части монолита: резка/проверка/сборка/нумерация/diff   V pack→join побайтно; V check; V отказы; V renumber     PASS

## Золотые случаи ТЗ

### Блок 8 (жизненный цикл и публикация)

    8.1  свежий репозиторий: resume каркас+doctor+ДАЛЬШЕ                       PASS
    8.2  имитация Upload file: resume пересобирает и ДАЛЬШЕ без вопроса        PASS
    8.3  загружен только монолит: unpack разворачивает поставку                PASS
    8.4  каскад ref: ann у B и C, строки INDEX, CASCADE                        PASS
    8.5  противоречие с доказанной: A получает ref, каскад                     PASS
    8.6  A доказана: dependents переходят в abs                                PASS
    8.8  возврат до закрытия детей отклонён; return_due; новый оператор;       PASS
         возврат без нового угла отклонён; лимит глубины ветвления соблюдается
    8.9  рецепт спуска без полноты: lint отказывает                            PASS
    8.10 guard разрешает WRK след своей задачи                                 PASS
    8.11 секрет в диффе блокирует пуш                                          PASS

### Блок 11.7 (посев и precheck)

    посев без параметра отклонён                                               PASS
    посев без эталона отклонён                                                 PASS
    эталон = свой прогон отклонён                                              PASS
    пол долг LIT: большой перебор запрещён                                     PASS
    приз диапазон на классике без нового вопроса отклонён                      PASS
    необъявленная смена предмета помечена                                      PASS
    precheck: расхождение с эталоном при чистых своих данных                   PASS

### Блок 12.7 (понимание развилки)

    CHK при долге проверки; LIT раньше WRK при debt_lit; PLN при return_due;   PASS
    AUD при drift; EUR при khi<12 и открытых вопросах; WRK при ready;
    SYN при cards_n>=8; IDE при idle; занятая роль пропускается;
    отсутствие модуля: blk и выход, не догадки

### Блок 17.12 (автопотолки)

    дефицит вычислен со списком файлов; поднятие x1->x2; второе поднятие       PASS
    в том же этапе отклонено; дефицит без списка файлов отклонён; жёсткий
    потолок рычагом не поднять; auto-источник на HUMAN-ONLY отклонён; отчёт
    содержит строку АВТОПОТОЛОК; поднятие после безсдвигового этапа отклонено;
    серия без сдвига: поднятие отклонено; ВЫКЛ соблюдается в новой сессии
    (дефицит без списка файлов — R P2-29: проверка вынесена до расчёта дефицита, достижима)

### Блок 19.5 (github-режим)

    захват 201 + локальное зеркало; второй 422; guard без захвата отказывает;  PASS
    slice github agents=1 удалённо; release DELETE+sha; снятие брошенного
    эпоха+1; лимит трёх агентов

### Блок 25 (vol — части монолита)

    pack → join побайтно (sha256 каждого файла); каждая часть <= 200000 Б,     PASS
    каждый python-фрагмент ast.parse; изменённый байт → join отказывает
    с именем файла; пропущенный фрагмент → join отказывает; часть выше
    предела → check отказывает; повторная резка мельче валидна и побайтна;
    renumber после дробления (3-1/3-2) → сквозная нумерация, check+join OK;
    diff называет изменённый файл; MONVOL карантинится upgrade и не
    коммитится (.gitignore); unpack совместим с монолитом без фрагментов;
    pack отказывает на хвосте не в один \n; check отказывает на секрете

### Блок 26 (P0 — гейты публикации и прав)

    publish/merge — общий гейт: состояние/вердикт из отчёта, фиксация      PASS
    этапа (карточка/data/JOURNAL/INDEX), precheck-Самопроверка, lint;
    local не печатает PUSH OK; рычаг ПУБЛИКУЙ не форсит ЗЕЛЕНО;
    guard берёт задачу из замка; роль/владелец обязательны в depend/
    cascade/ceiling/branch/intake/cost/task/index/journal/inbox; матрица
    прав покрыла DEPEND/BRANCH/ceiling/CASCADE/CEIL/COST/PRECHECK/INTAKE,
    cascade создаёт CASCADE с intent=create; лимит агентов по всем живым
    замкам; prf требует CHK другим агентом (V<n>.md), ref — контрпример;
    index гейтит emp→prf; precheck — AST-интерпретатор вместо eval

## Группы песочниц

    A  ядро b25 + guard 6.1: захват, срез, задача под потолком, guard, расшифровка,
       doctor, отчёт, рычаги, пуш/СТОП, precheck, lint, INDEX.md, prior, card-get
    B  8.1-8.11: resume, Upload file, unpack, каскад, противоречие, abs, рецепт,
       слияние, секрет, монолит .gitignore
    C  11.7: посев и precheck на эталоне
    D  12.7: девять состояний развилки + отсутствующий модуль + flow/decompile
    E  17.12: автопотолки, факт, ВЫКЛ, CEILING.md
    F  19.5: mock GitHub API (201/422/DELETE+sha/эпоха+1/лимит трёх)
    G  prior/cost/park/intake/migrate/кэш/branch/CORRUPT
    P  P0-1..11: гейт publish/merge из отчёта, фиксация+Самопроверка, guard из замка,
       обязательные роль/владелец, матрица прав, лимит агентов, prf/ref основания,
       гейт истины index, AST-precheck (негативные, падают на b27)
    Q  P1-12..27: кэш по телам карточек, ready без замороженных, lint (короткий INDEX/
       LaTeX/циклы), flow GOTO в IF, task cost>0/потолок, report state/verdict/reason/source,
       бюджет<=18000, branch returned, след по задаче+аренда, guard/release github, токен не
       в argv, unborn git rm --cached, git<2.28 SKIP, словарь %s (негативные, падают на b28)
    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,
       повторная резка, renumber, diff, MONVOL карантин/.gitignore, unpack-совместимость
    R  P2 (этап 4): P2-30 читатели (inbox read/task list/ledger show/birth list/branch get/
       depend get), P2-32 регенерация INDEX.md/CEILING.md, P2-33 lint «неполнота» (не «сирота»),
       P2-36 doctor/selftest --quiet, P2-34 переиспользование через месяц, P2-29 честные golden
       блоков 20 (def/резерв исключены), 21 (EDT без рычага/init идемпотентен), 6 (локальный
       эпоха+1), 17.12 (дефицит без списка файлов). Негативные work/p2_negative.py падают на b29.
    S  этап 5: vol log — ТДВ реестра частей с 6 полями, НС, накопительный счётчик проверок;
       tokens est офлайн помечен как оценка (хук tiktoken при наличии). Крупные группы P/Q/R/V
       вынесены в top-level def (cmd_selftest уменьшен, резка по def безопаснее).

## Измеренные входы по ролям

Оценка qwr-bytes/1 (кириллица 4.4 байта/токен, прочее 3.6), не счётчик платформы.
Вход = шлюз + карточка + ролевой файл + needs + срез 1500 + расшифровка 500.

    роль  шлюз  карточка  роль-файл  needs  срез  расшифровка  вход   <=18000  цель 12000
    PLN   1714  240       544        3068   1500  500          7566   да       да
    WRK   1714  222       418        3068   1500  500          7422   да       да
    EUR   1714  230       398        3068   1500  500          7410   да       да
    CHK   1714  224       396        3068   1500  500          7402   да       да
    LIT   1714  219       381        2659   1500  500          6973   да       да
    IDE   1714  259       449        3068   1500  500          7490   да       да
    SYN   1714  244       395        2659   1500  500          7012   да       да
    AUD   1714  231       383        2659   1500  500          6987   да       да
    EDT   1714  178       313        1168   1500  500          5373   да       да

needs max по ролям = 3068 <= 6000. Шлюз 1714 <= 3000. Карточки <= 800, ролевые файлы <= 2500.
Лимиты накладных не поднимались; превышение лечилось сжатием текста (шлюз 2971 -> 1714).

## Замечание о счётчике

В среде сборки отсутствует pip/tiktoken, поэтому счётчик платформы недоступен. Все объёмы —
оценка qwr-bytes/1 с явной пометкой «оценка». Точный расход в рабочем репозитории берётся
из счётчика платформы; оценка за точный расход не выдаётся (проверено в отчёте, блок 9).
```

### Файл `.gitignore`
```text
# analysis artifacts — never committed to the live repo (block 22.5)
*MONOLITH*.md
*MONVOL*.md
CHANGELOG.md
REMOVED.txt
MEASURE*.md
*.analysis.md
# quarantine, caches, secrets
qwr/quarantine/
__pycache__/
*.pyc
.env
```

## Футер

```json
{"part": 1, "of": 5, "composite": "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31", "files": [{"path": "README.md", "frag": [1, 1], "bytes": 18286, "sha256": "bf816af02c13f5b479e39a99394732c56d1ebade4ac9a5e21bc9a54f39a218a8"}, {"path": "qwr/GUIDE.md", "frag": [1, 1], "bytes": 36649, "sha256": "10f60320d78697d7da999f3bfff372c6171f92ac68ae68855d769a4a9b1cd55d"}, {"path": "qwr/HANDBOOK.md", "frag": [1, 1], "bytes": 21840, "sha256": "669aba8f6905dcb56756414ee7ddcc405fd2e6100f4cf4cd7b273c8d0d37b7ae"}, {"path": "SELFTEST.md", "frag": [1, 1], "bytes": 20135, "sha256": "89d3e8e78980338ddbf20b47147b03be46409fc22119dfa79e66e6218a0b2b89"}, {"path": ".gitignore", "frag": [1, 1], "bytes": 218, "sha256": "5b7902cd481df3a256536aaf13e39f0af02b0c1176cda6e7411583c6af3c68a9"}], "prev": "", "next": "QWR_v1.1_MONVOL2.md"}
```
