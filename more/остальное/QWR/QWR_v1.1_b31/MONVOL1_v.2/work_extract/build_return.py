import hashlib
changed = ['README.md','qwr/GUIDE.md','qwr/HANDBOOK.md','SELFTEST.md']
meta={}
for f in changed:
    b=open(f,'rb').read()
    meta[f]=(len(b), hashlib.sha256(b).hexdigest())

# ---- RETURN.md : same markers/fences as monolith ----
parts=["# Возврат части QWR v1.1 MONVOL1 — изменённые файлы (для vol-конвейера владельца)\n",
       "# Только изменённые файлы целиком, в маркерах «Файл `путь`» и оградах text. .gitignore не изменён.\n"]
for f in changed:
    body=open(f,encoding='utf-8').read()
    parts.append(f"\n### Файл `{f}`\n```text\n{body}```\n")
open('QWR_v1.1_MONVOL1_RETURN.md','w',encoding='utf-8').write(''.join(parts))

# ---- OTCHET.md ----
def row(f):
    n,s=meta[f]; return f"| {f} | {n} | {s} |"
tbl="\n".join(row(f) for f in changed)

otchet=f"""# OTCHET — QWR v1.1 MONVOL1 (часть 1 из 5)

Проверяющая нейросеть: Qwen. Работа офлайн: файлы созданы в песочнице, в репозиторий
ничего не отправлялось. Код инструмента не запускался, о прогонах не заявляется.
Источник истины о поведении — «Контракт инструмента» в паспорте + взаимная сверка пяти
файлов части. Спорное вынесено в вопросы владельцу.

## Итог

- Изменены 4 файла: README.md, qwr/GUIDE.md, qwr/HANDBOOK.md, SELFTEST.md.
- .gitignore — подтверждённого дефекта нет, не изменён и не возвращается.
- Паспорт части и футер — не правлены (исключение «вынужденная резка» не наступило).
- Всего 39 минимальных правок (перечень ниже). Смысл протокола, инварианты G10, числа
  LIMITS/CEILINGS/бюджетов, таблицы измеренных входов, коэффициенты 4.4/3.6, tally 167 —
  не менялись. Статусы PASS не повышались, новых проверок не добавлено.
- Размер части после правок ≈ 118 кБ (< 200000 Б) — резка на MONVOL1-1/-2 не требуется.
- Секретов нет (токен только QWR_TOKEN, в файлах не встречается). Ссылок на несуществующие
  файлы поставки нет: work/*.py и REESTR_MONVOL.md везде помечены «вне поставки».

## Список правок (что / зачем / какой дефект закрыт)

### qwr/HANDBOOK.md (18 правок)
1. K6: «Источник истины — монолит» → поставка (код qwr.py + MANIFEST.json); монолит/MONVOL —
   артефакты анализа. Закрыто противоречие с GUIDE («единственный источник — код») и статусом монолита.
2. K2: «Запуск иbootstrap» → «Запуск и bootstrap» (пропущенный пробел).
3. §1 шаг 3: `need` → `need --role R` (синопсис GUIDE требует --role).
4. K14: §1 шаг 4 `task new --role R` → `--role PLN` + пометка «создание задач — только PLN
   (create_only a2a/tasks/)». Унификация с синопсисом GUIDE и матрицей прав.
5. K8: §1 шаг 5 «Работа с карточками: card, …» → карточка fixrealm создаётся файлом через
   guard --intent create (cards — create_only); card --role R читает карточку роли. Закрыто смешение.
6. §1 шаг 6: guard дополнен --owner O и --intent create|write|append (синопсис; create_only требует create).
7. K9: §1 шаг 7 «Вердикт ЗЕЛЕНО/ПУБЛИКОВАТЬ» → раздельные оси СОСТОЯНИЕ: ЗЕЛЕНО и ВЕРДИКТ:
   ПУБЛИКОВАТЬ; report дополнен --role/--owner. Закрыто смешение осей отчёта.
8. K5: §1 шаг 9 гейт публикации «штамп версии, провенанс…» → канон блока 26: состояние/вердикт
   из last_report, фиксация card/data/JOURNAL/INDEX, Самопроверка, lint; local без PUSH OK.
9. K1: §3 «165 проверок, A–G+P+Q+R+V» → «167 проверок, A–G+P+Q+R+S(этап 5)+V». Канон части.
10. §2 шаг 5: work/p0_negative.py, p1_negative.py, p2_negative.py помечены «вне поставки».
11. §3: work/p*_negative.py помечены «вне поставки».
12. K5/K9: модель угроз, строка Force-push/пуш красного: «вердикт ЗЕЛЕНО, штамп версии,
    провенанс» → «СОСТОЯНИЕ ЗЕЛЕНО + ВЕРДИКТ ПУБЛИКОВАТЬ из отчёта, фиксация, lint».
13. K4: схема BRANCH.tsv приведена к GUIDE: point, card, question, parent, depth,
    branches_tried, status (open|done|park|ref|ann|returned), next_angles, at; exhaust → park.
14. K16: BIRTHS.tsv уточнён каталог a2a/births/ (4 колонки); inbox.jsonl — 5 колонок.
15. Метрика idle приведена к канону GUIDE: ready_n=0, open_q=0, debt_chk=0, agents=0,
    lit_active=0, return_due=0 (было усечено).
16. Определение «Этап» дополнено этапом 5 (реестр частей и учёт токенов).
17. K7: root reset «Сброс песочницы: удалить fixrealm/, a2a/…» — добавлено «только
    синтетическая песочница/копия; в живом репозитории запрещено (G10)». Закрыт риск нарушения G10.
18. K3: сквозной пример полностью переписан под контракт: PLN создаёт задачи T1/T2; WRK
    исполняет и фиксирует emp (guard create по cards/data, index append полными 12 колонками,
    depend add, journal, cost record, task status done); CHK (другой владелец c1) закрывает
    проверку с data/V1.md; index append emp→prf (гейт proof+закрытая CHK); cascade prf
    пересчитывает опоры (A0101 cnd→abs), истину не меняет; report --state ЗЕЛЕНО --verdict
    ПУБЛИКОВАТЬ --reason (≤10 слов); release; publish. Номера формата A#### (A0100/A0101) вне
    резерва A9001–A9099. Только команды из синопсиса GUIDE. Закрыты: смешение осей, cascade prf
    без флагов/CHK, guard write по create_only, task new под WRK, формат номеров, «...» в строке
    index, «card ...».

### qwr/GUIDE.md (4 правки)
19. K14: синопсис report дополнен [--reason R] [--exact --source S] (контракт и HANDBOOK их используют).
20. Синопсис branch new: [--status …] дополнен статусом returned (P1-нарратив «branch new принимает
    returned» + контракт «return из open/returned»).
21. work/p1_negative.py помечен «вне поставки».
22. work/p2_negative.py помечен «вне поставки».

### README.md (7 правок)
23. K10: English Verification — golden 8/11.7/12.7/17.12/19.5 → +25/26/27; добавлены 167 и группы
    A–G+P+Q+R+S+V.
24. Русский Verification — аналогично +25/26/27, 167, группы (сверка с GUIDE/SELFTEST; было устарело).
25. K10: добавлен English-раздел «P1 fixes (block 27)» (паритет с русским, кратко).
26. K10: добавлен English-раздел «P2 fixes and handbook (block 28, stage 4)».
27. K10: добавлен English-раздел «Monolith part registry (stage 5)» (группа S, 167 PASS).
    Структура English first, Russian below сохранена; цифры не менялись.
28. Русский нарратив P1: work/p1_negative.py помечен «вне поставки».
29. Русский нарратив P2: work/p2_negative.py помечен «вне поставки».

### SELFTEST.md (10 правок)
30. K11: шапка «сборка b30» → «сборка b31» (согласовано с композитом b31 и содержимым этапа 5).
    Исторические b28/b29/b30 в нарративе не тронуты.
31. K13: строка приёмки блока 0 «Word/docx запрещён, Markdown без LaTeX» → «Markdown без LaTeX;
    docx запрещён политикой (см. ниже)». PASS сохранён только для покрытой части.
32. K13: примечание под таблицей: контрактом lint покрыты LaTeX/циклы/Самопроверка/INDEX.md;
    отдельной docx-проверки в контракте нет; lint-пометка docx (GUIDE A0109) требует подтверждения
    кодом. FAIL без кода не ставился.
33. K12: строка приёмки 26 → группа P (гейт publish/merge, guard из замка).
34. K12: строка приёмки 27 → группа Q (P1-12..27, негативные падают на b28).
35. K12: строка приёмки эт.5 → группа S (vol log ТДВ, tokens est оценка).
36. K12: добавлен золотой раздел «Блок 27 (P1…)» по составу группы Q (без новых проверок).
37. K16: порядок групп песочниц унифицирован под шапку A–G+P+Q+R+S+V (V перенесена после S).
38. «Итог прогона»: work/p2_negative.py помечен «вне поставки».
39. Группа R: work/p2_negative.py помечен «вне поставки».

## Отклонённые кандидаты

- K15, подпункт «fr/BR ANCH.tsv — опечатка»: НЕ подтверждён в этой копии паспорта. Строки
  матрицы PLN и EUR содержат корректное «fr/BRANCH.tsv» (монолит, строки 86 и 88):
  «| PLN | W0+a2a/ledger.tsv,fr/TERMS.md,fr/DEPEND.tsv,fr/BRANCH.tsv,a2a/ceiling.tsv | …»
  «| EUR | W0+a2a/tasks/{{task}}.tsv,fr/DEPEND.tsv,fr/BRANCH.tsv,a2a/ceiling.tsv | …»
  Пробела «BR ANCH» нет. Если опечатка есть в другой части — паспорт одинаков во всех частях,
  правка синхронная EDT; в этой части править нечего.
- Остальные кандидаты K1–K14, K16 подтверждены цитатами и исправлены (K15 — частично, см. ниже).

## Вопросы владельцу (спорное, семантика не выдумывалась)

1. task new --role: семантика флага — роль-создатель (PLN) или роль-исполнитель задачи?
   Синопсис GUIDE показывает --role PLN, матрица даёт create_only a2a/tasks/ только PLN.
   HANDBOOK унифицирован под --role PLN; подтвердить semantics по коду.
2. cost record [--exact]: требует ли --source (как report)? Контракт уточняет exact+source только
   для report. Синопсис cost record не менялся — подтвердить.
3. precheck --predicate: синтаксис предиката не описан в человеческом слое части 1. В сквозном
   примере использован placeholder <приёмка> с пометкой «синтаксис — в коде». Подтвердить синтаксис
   или дать канонический пример предиката.
4. Закрытый статус задачи: токен (done?) не перечислен в человеческом слое части 1 (есть open/blk,
   «закрытая задача CHK»). В примере task status --status done по аналогии с ветками (done) —
   подтвердить токен по коду.
5. P2-28: назначен этой части («Дефекты этой части: P2-28, P2-29, P2-33, P2-35»), реестр говорит
   «P2-28…P2-36 закрыты этапом 4», но нарративы README/GUIDE — «P2-29…P2-36», описания P2-28 нет
   нигде. Неполнота реестра: что такое P2-28, закрыт ли, описать или скорректировать принадлежность.
6. BIRTHS.tsv: точный путь a2a/births/BIRTHS.tsv? Матрица C0=a2a/births/*, схема — BIRTHS.tsv.
   В HANDBOOK уточнено «a2a/births/»; подтвердить имя файла.
7. docx-пометка lint (GUIDE A0109): реализована ли кодом? В контракте lint docx не назван
   (только LaTeX/циклы/Самопроверка/INDEX.md). SELFTEST блок 0 PASS оставлен для покрытой части;
   docx вынесен как «требует подтверждения кодом».
8. INDEX.tsv: колонка bases — агрегатная опора (abs/cnd) или список id оснований? В примере
   использовано abs/cnd (по «колонка опора» и depend ground). Колонки card/data — пути относительно
   fixrealm/ (cards/A####.md, data/…). Подтвердить конвенцию.

## Дефекты паспорта (для синхронной правки EDT во всех частях; здесь паспорт не правился)

- Контракт: «selftest — A–G+V+P+Q+R (165)» устарело. Канон: 167, группы A–G+P+Q+R+S+V
  (так в README/GUIDE/SELFTEST). Порядок V перед P тоже расходится с каноном.
- Контракт: «index/journal/birth/inbox — append+read/list (12 колонок)» двусмысленно: 12 колонок
  только у INDEX.tsv; BIRTHS.tsv — 4 (owner, role, task, at), inbox.jsonl — 5 (from, to, kind, text, at)
  по схемам HANDBOOK. Рекомендуется EDT: «index — append+read/list (INDEX.tsv 12 колонок);
  journal/birth/inbox — append+read/list».
- Реестр дефектов: P2-28 назначен части, но не описан (см. вопрос 5) — неполнота реестра.
- «fr/BR ANCH.tsv»: в этой копии не обнаружено (см. отклонённые); при наличии в других частях —
  синхронная правка EDT.

## Новые байты и sha256 изменённых файлов (посчитано в песочнице)

| файл | байт | sha256 |
|---|---|---|
{tbl}

.gitignore не изменён: 218 Б, sha256 5b7902cd481df3a256536aaf13e39f0af02b0c1176cda6e7411583c6af3c68a9.

## Напоминание владельцу

После интеграции владелец пересобирает манифест (manifest --build N+1) и гоняет
doctor / flow / selftest. Проверяющая нейросеть их НЕ запускает (код не запускался,
о прогонах не заявляется). Части MONVOL и реестр REESTR_MONVOL.md — вне поставки;
work/*.py — вне поставки.
"""
open('QWR_v1.1_MONVOL1_OTCHET.md','w',encoding='utf-8').write(otchet)
print("RETURN bytes:", len(open('QWR_v1.1_MONVOL1_RETURN.md','rb').read()))
print("OTCHET bytes:", len(open('QWR_v1.1_MONVOL1_OTCHET.md','rb').read()))
for f in changed: print(f, meta[f])
