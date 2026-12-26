# QWR v1.1 — МОНОЛИТ, ЧАСТЬ 5 ИЗ 5
НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ. Только анализ.
composite: QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31 | байт: 108250 | предел: 200000 | цель: 150000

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

Каждый python-фрагмент обязан проходить ast.parse отдельно. Правь дефекты этой части по реестру ID, на каждый — регрессионный тест, который падает на старом коде. Не поднимать жёсткие LIMITS/CEILINGS, не вшивать предметную математику, не резать внутри def/class/строки, FENCE строить в рантайме. Пройдено: ast.parse фрагмента, selftest зелёный, дефект закрыт тестом. Сборка сверит sha256 целого файла при join; изменённый байт без правки футера — отказ.
Дефекты этой части: P0-1…P0-11, P1-12…P1-27, P2-30/32/34/36.

## Состав части

| файл | байт | sha256 | фрагмент |
|---|---|---|---|
| qwr/bot/bin/qwr.py | 293465 | 3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b | 3/3 |

## Тела файлов

### Файл `qwr/bot/bin/qwr.py` ЧАСТЬ 3/3
```python


def _st_group_R(C):
    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run
    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv
    has_git = C.has_git; git_ok = C.git_ok; git_reason = C.git_reason
    # --- group R: P2 regression (этап 4) ---
    rr = mkrepo("p2reg"); run(rr, "init"); run(rr, "manifest", "--build", "26")
    rbig = "значение\tтест\n" + "".join(f"{i}\t{i*i}\n" for i in range(60))
    mkcard(rr, "A9800", truth="emp", nov="knw", data=rbig, extra="рецепт: параметр n=10, версия 1\n")
    mkcard(rr, "A9801", truth="hyp", nov="unc")
    run(rr, "claim", "--role", "PLN", "--owner", "pa")
    # P2-30 читатели
    run(rr, "task", "new", "--id", "T9800", "--role", "PLN", "--owner", "pa", "--block", "A9800-A9810",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9800")
    rc, out = run(rr, "task", "list"); ck("P2-30 task list показывает задачу", rc == 0 and "T9800" in out, out[:80])
    rc, out = run(rr, "ledger", "show"); ck("P2-30 ledger show показывает блок", rc == 0 and "T9800" in out, out[:80])
    run(rr, "birth", "--owner", "pa", "--role", "PLN", "--task", "T9800")
    rc, out = run(rr, "birth", "list"); ck("P2-30 birth list показывает рождение", rc == 0 and "pa" in out, out[:80])
    run(rr, "inbox", "--from", "pa", "--to", "WRK", "--kind", "note", "--text", "приветствие", "--role", "PLN", "--owner", "pa")
    rc, out = run(rr, "inbox", "read"); ck("P2-30 inbox read показывает сообщение", rc == 0 and "приветствие" in out, out[:80])
    run(rr, "branch", "new", "--point", "B9800", "--question", "q", "--by", "pa", "--role", "PLN", "--owner", "pa")
    rc, out = run(rr, "branch", "get", "--point", "B9800"); ck("P2-30 branch get возвращает точку", rc == 0 and "B9800" in out, out[:80])
    run(rr, "depend", "add", "--id", "A9801", "--base", "A9800", "--by", "pa", "--role", "PLN", "--owner", "pa")
    rc, out = run(rr, "depend", "get", "--id", "A9801"); ck("P2-30 depend get возвращает опору", rc == 0 and "A9800" in out, out[:80])
    # P2-32 регенерация INDEX.md / CEILING.md
    w(rr, "fixrealm/cards/A9803.md", "# A9803\n\nформулировка: тест\nистина: hyp\nновизна: unc\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента pa\nверсия: " + composite_ver() + "\nпараметр: n\nэталон: e источник: s\nтест: 1e4\nпол: ссылка\nприз: инвариант ранг:высокий\nсмена предмета: нет\n\n## Допущения\n\nнет\n")
    run(rr, "index", "append", "--row", "A9803\thyp\tunc\tтест A9803\tпрогон\tfixrealm/cards/A9803.md\t\t\tactive\t" + composite_ver() + "\t" + now() + "\tpa", "--role", "PLN", "--owner", "pa", "--by", "pa")
    _imd = os.path.join(rr, "fixrealm", "INDEX.md"); _itsv = os.path.join(rr, "fixrealm", "INDEX.tsv")
    ck("P2-32 INDEX.md перегенерирован после append", os.path.isfile(_imd) and "A9803" in rd(rr, "fixrealm/INDEX.md") and os.path.getmtime(_imd) >= os.path.getmtime(_itsv), "")
    run(rr, "ceiling", "set", "--key", "ops", "--value", "1e6", "--role", "PLN", "--owner", "pa", "--by", "pa")
    ck("P2-32 CEILING.md перегенерирован после set", os.path.isfile(os.path.join(rr, "fixrealm", "CEILING.md")), "")
    # P2-33 терминология «неполнота»
    w(rr, "fixrealm/cards/A9804.md", "# A9804\n\nформулировка: тест\nистина: emp\nновизна: knw\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента pa\nверсия: " + composite_ver() + "\n\n## Допущения\n\nнет\n")
    with open(os.path.join(rr, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write("A9804\temp\tknw\tтест\tпрогон\tfixrealm/cards/A9804.md\t\t\tactive\t" + composite_ver() + "\t" + now() + "\tpa\n")
    rc, out = run(rr, "lint"); ck("P2-33 lint называет неполноту (не сироту)", rc == 1 and "неполнота" in out and "сирот" not in out, out[:120])
    # P2-36 тихий режим doctor
    rc, out = run(rr, "doctor", "--quiet"); ck("P2-36 doctor --quiet только вердикт", rc == 0 and "DOCTOR OK" in out and "PASS\t" not in out, out[:80])
    # P2-29 честные golden блоков 0/20/21/6/17.12
    r20 = mkrepo("p29triage")
    mkcard(r20, "A9805", truth="def", nov="unc")
    mkcard(r20, "A9001", truth="emp", nov="unc", data="x\ty\n1\t2\n")
    mkcard(r20, "A9806", truth="emp", nov="unc", data="x\ty\n1\t2\n")
    rc, out = run(r20, "slice")
    try: dl = json.loads(out).get("debt_lit")
    except Exception: dl = None
    ck("P2-29 блок20: def и резерв A9001 исключены из долга", dl == 1, f"debt_lit={dl}")
    rc, out = run(rr, "guard", "--role", "EDT", "--owner", "e", "--paths", "qwr/bot/mod/fix.txt", "--intent", "write")
    ck("P2-29 блок21: EDT без рычага не правит протокол", rc == 1 and "рычаг" in out, out[:80])
    rc1, _ = run(rr, "init"); rc2, _ = run(rr, "init")
    ck("P2-29 блок21: init идемпотентен", rc1 == 0 and rc2 == 0, "")
    r6 = mkrepo("p29epoch")
    old = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
    w(r6, "qwr/bot/a2a/locks/PLN.json", json.dumps({"epoch": 5, "owner": "old", "task": "", "born_at": old, "ver": composite_ver()}))
    run(r6, "claim", "--role", "PLN", "--owner", "new")
    try: ep = json.loads(rd(r6, "qwr/bot/a2a/locks/PLN.json")).get("epoch")
    except Exception: ep = None
    ck("P2-29 блок6: локальный захват брошенного → эпоха+1", ep == 6, f"epoch={ep}")
    run(rr, "task", "new", "--id", "T9997", "--role", "PLN", "--owner", "pa", "--block", "A9990-A9999",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9800")
    rc, out = run(rr, "ceiling", "auto", "--task", "T9997", "--trigger", "deficit", "--role", "PLN", "--owner", "pa")
    ck("P2-29 блок17.12: дефицит без списка файлов отклонён", rc == 1 and "без списка файлов" in out, out[:80])
    # P2-34 золотой переиспользования через месяц
    month_ago = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cp = os.path.join(rr, "fixrealm", "cards", "A9800.md")
    t = open(cp, encoding="utf-8").read().replace("провенанс: черновик агента selftest", "провенанс: черновик агента legacy " + month_ago)
    open(cp, "w", encoding="utf-8").write(t)
    rc, out = run(rr, "prior", "--query", "A9800")
    found = rc == 0 and "A9800" in out
    rc2, out2 = run(rr, "card-get", "--id", "A9800")
    reuse = found and rc2 == 0 and "рецепт: параметр n=10" in out2 and "Самопроверка" in out2
    ck("P2-34 переиспользование через месяц: prior находит, card-get полный рецепт", reuse, out2[:80])
    run(rr, "release", "--role", "PLN", "--owner", "pa")


def _st_group_V(C):
    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run
    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv
    has_git = C.has_git; git_ok = C.git_ok; git_reason = C.git_reason
    # --- group V: vol — части монолита (блок 25, этап 1) ---
    vp = mkrepo("volpack"); run(vp, "init"); run(vp, "manifest", "--build", "26")
    pdir = os.path.join(tmp, "vol_parts")
    rc, out = run(vp, "vol", "pack", "--out", pdir)
    ck("V pack собран", rc == 0 and "PACK OK" in out, (out.splitlines() or [""])[0])
    pnames = sorted((f for f in os.listdir(pdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(pdir) else []
    okc, detc = True, []
    for f in pnames:
        sz = os.path.getsize(os.path.join(pdir, f))
        rc2, out2 = run(vp, "vol", "check", "--file", os.path.join(pdir, f))
        okc = okc and rc2 == 0 and sz <= 200000
        if rc2 != 0 or sz > 200000: detc.append(f + ": " + (out2.splitlines() or [""])[0])
    ck("V каждая часть <=200000, check OK (паспорт, sha, ast.parse)", okc, "; ".join(detc[:2]))
    jdir = os.path.join(tmp, "vol_joined")
    rc, out = run(vp, "vol", "join", "--dir", pdir, "--out", jdir)
    same = rc == 0 and "JOIN OK" in out
    for rel in EXPECTED_FILES:
        fp = os.path.join(jdir, rel)
        same = same and os.path.isfile(fp) and open(os.path.join(vp, rel), "rb").read() == open(fp, "rb").read()
    ck("V pack→join побайтно, sha256 каждого файла", same, (out.splitlines() or [""])[0])
    # изменённый байт во фрагменте -> join отказывает с именем файла
    tdir = os.path.join(tmp, "vol_tamper")
    if os.path.isdir(pdir): shutil.copytree(pdir, tdir)
    for f in pnames:
        txt = rd(tdir, f)
        if "protocol tools" in txt:
            w(tdir, f, txt.replace("protocol tools", "protocol toolz", 1)); break
    rc, out = run(vp, "vol", "join", "--dir", tdir, "--out", os.path.join(tmp, "vol_j2"))
    ck("V изменённый байт: join отказывает с именем файла", rc == 1 and "qwr/bot/bin/qwr.py" in out, (out.splitlines() or [""])[0])
    # пропущенный фрагмент (удалена последняя часть) -> join отказывает
    mdir = os.path.join(tmp, "vol_missing")
    if os.path.isdir(pdir): shutil.copytree(pdir, mdir)
    if pnames:
        os.remove(os.path.join(mdir, pnames[-1]))
        rc, out = run(vp, "vol", "join", "--dir", mdir, "--out", os.path.join(tmp, "vol_j3"))
        ck("V пропущенный фрагмент: join отказывает", rc == 1 and "qwr.py" in out, (out.splitlines() or [""])[0])
    else:
        ck("V пропущенный фрагмент: join отказывает", False, "pack не собрал части")
    # часть выше предела -> check отказывает; повторная резка мельче валидна и побайтна
    odir = os.path.join(tmp, "vol_over")
    if os.path.isdir(pdir): shutil.copytree(pdir, odir)
    if pnames: w(odir, pnames[0], rd(odir, pnames[0]) + "\n" + "филлер " * 20000 + "\n")
    rc, out = run(vp, "vol", "check", "--file", os.path.join(odir, pnames[0]))
    ck("V часть выше предела: check отказывает", rc == 1 and "предел" in out, (out.splitlines() or [""])[0])
    sdir = os.path.join(tmp, "vol_small")
    rc, out = run(vp, "vol", "pack", "--out", sdir, "--target", "100000", "--max-bytes", "120000")
    snames = sorted((f for f in os.listdir(sdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(sdir) else []
    oks = rc == 0 and len(snames) > len(pnames)
    for f in snames:
        rc2, _ = run(vp, "vol", "check", "--file", os.path.join(sdir, f)); oks = oks and rc2 == 0
    jdir2 = os.path.join(tmp, "vol_joined2")
    rc, out = run(vp, "vol", "join", "--dir", sdir, "--out", jdir2)
    same2 = rc == 0
    for rel in EXPECTED_FILES:
        fp = os.path.join(jdir2, rel)
        same2 = same2 and os.path.isfile(fp) and open(os.path.join(vp, rel), "rb").read() == open(fp, "rb").read()
    ck("V повторная резка мельче: части валидны, сборка побайтна", oks and same2, (out.splitlines() or [""])[0])
    # renumber: имена после дробления нейросетью (3-1/3-2) со старыми номерами -> сквозная нумерация
    rdir = os.path.join(tmp, "vol_renum")
    if os.path.isdir(sdir): shutil.copytree(sdir, rdir)
    if len(snames) >= 4:
        os.rename(os.path.join(rdir, snames[2]), os.path.join(rdir, "QWR_v1.1_MONVOL3-1.md"))
        os.rename(os.path.join(rdir, snames[3]), os.path.join(rdir, "QWR_v1.1_MONVOL3-2.md"))
    rc, out = run(vp, "vol", "renumber", "--dir", rdir)
    rnames = sorted((f for f in os.listdir(rdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(rdir) else []
    okr = rc == 0 and rnames == [f"QWR_v1.1_MONVOL{i}.md" for i in range(1, len(snames) + 1)]
    for f in rnames:
        rc2, _ = run(vp, "vol", "check", "--file", os.path.join(rdir, f)); okr = okr and rc2 == 0
    rc, out = run(vp, "vol", "join", "--dir", rdir, "--out", os.path.join(tmp, "vol_j4"))
    ck("V renumber после дробления: нумерация, check+join OK", okr and rc == 0, (out.splitlines() or [""])[0])
    # diff двух поставок через части
    vp2 = mkrepo("volpack2"); run(vp2, "init"); run(vp2, "manifest", "--build", "26")
    w(vp2, "README.md", rd(vp2, "README.md") + "\nдобавлена строка для diff\n")
    pdir2 = os.path.join(tmp, "vol_parts2")
    run(vp2, "vol", "pack", "--out", pdir2)
    rc, out = run(vp, "vol", "diff", "--old", pdir, "--new", pdir2)
    ck("V diff частей: изменённый файл назван", rc == 0 and "README.md" in out and "ИЗМЕНЁН" in out, (out.splitlines() or [""])[0])
    # MONVOL карантинится upgrade и не коммитится
    w(vp, "QWR_v1.1_MONVOL1.md", "# часть для анализа\n")
    w(vp, "sub/QWR_v1.1_MONVOL9.md", "# часть в подпапке\n")
    rc, out = run(vp, "upgrade", "--by", "selftest")
    gi = rd(vp, ".gitignore")
    quar = os.path.join(vp, "qwr", "quarantine")
    qok = rc == 0 and "*MONVOL*.md" in gi and not os.path.isfile(os.path.join(vp, "QWR_v1.1_MONVOL1.md")) \
          and os.path.isdir(quar) and any("MONVOL1" in f for f in os.listdir(quar)) \
          and any("MONVOL9" in f for f in os.listdir(quar))
    ck("V upgrade карантинит MONVOL как MONOLITH", qok, (out.splitlines() or [""])[0])
    w(vp, "QWR_v1.1_MONVOL2.md", "# свежая часть для проверки ignore\n")
    if has_git:
        subprocess.run(["git", "init", "-q"], cwd=vp, capture_output=True, text=True)
        subprocess.run(["git", "add", "-A"], cwd=vp, capture_output=True, text=True)
        tracked = subprocess.run(["git", "ls-files"], cwd=vp, capture_output=True, text=True).stdout
        ck("V MONVOL не коммитится (.gitignore)", "MONVOL" not in tracked, "")
    else:
        ck("V MONVOL не коммитится (.gitignore)", True, "SKIP: git отсутствует", skip=True)
    # unpack обратно совместим с монолитом без фрагментов
    mono = "# QWR monolith (vol compat)\n\n"
    for rel in EXPECTED_FILES:
        body = rd(vp, rel)
        if not body: continue
        lang = "python" if rel.endswith(".py") else "text"
        mono += "### Файл `" + rel + "`\n\n" + FENCE + lang + "\n" + body + FENCE + "\n\n"
    only2 = os.path.join(tmp, "only2"); os.makedirs(os.path.join(only2, "qwr", "bot", "bin"))
    shutil.copyfile(os.path.join(vp, "qwr", "bot", "bin", "qwr.py"), os.path.join(only2, "qwr", "bot", "bin", "qwr.py"))
    w(only2, "QWR_MONOLITH.md", mono)
    rc, out = run(only2, "unpack", "--file", "QWR_MONOLITH.md")
    ck("V unpack совместим с монолитом без фрагментов", rc == 0 and "UNPACK OK" in out, (out.splitlines() or [""])[0])
    # pack отказывает на файле с неверным хвостом
    w(vp2, ".gitignore", rd(vp2, ".gitignore") + "\n")
    rc, out = run(vp2, "vol", "pack", "--out", os.path.join(tmp, "vol_bad"))
    ck("V pack отказ: хвост не ровно один \\n", rc == 1 and ".gitignore" in out, (out.splitlines() or [""])[0])
    # check отказывает на секрете в теле
    secdir = os.path.join(tmp, "vol_sec")
    if os.path.isdir(pdir): shutil.copytree(pdir, secdir)
    fake = "ghp_" + "a1" * 15
    if pnames and os.path.isdir(secdir):
        txt = rd(secdir, pnames[0]); i = txt.find(FENCE + "text\n") + len(FENCE) + 5
        w(secdir, pnames[0], txt[:i] + fake + " " + txt[i:])
    rc, out = run(vp, "vol", "check", "--file", os.path.join(secdir, pnames[0]))
    ck("V check отказ: секрет в теле", rc == 1 and "секрет" in out, (out.splitlines() or [""])[0])
    shutil.rmtree(tmp, ignore_errors=True)


def _st_group_S(C):
    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run
    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv
    has_git = C.has_git; git_ok = C.git_ok; git_reason = C.git_reason
    # --- group S: этап 5 — реестр частей (vol log) и учёт токенов ---
    vs = mkrepo("volreg"); run(vs, "init"); run(vs, "manifest", "--build", "26")
    sd = os.path.join(tmp, "vol_reg_parts"); run(vs, "vol", "pack", "--out", sd)
    sn = sorted((f for f in os.listdir(sd) if VOL_NAME_RE.match(f)), key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(sd) else []
    ok1 = ok2 = False; out2 = ""
    if sn:
        p1 = os.path.join(sd, sn[0])
        rc, out = run(vs, "vol", "log", "--file", p1, "--ns", "TestNS")
        ok1 = rc == 0 and "ТДВ" in out and "TestNS" in out and "| 1 |" in out
        rc2, out2 = run(vs, "vol", "log", "--file", p1, "--ns", "TestNS")
        ok2 = rc2 == 0 and "| 2 |" in out2
    ck("S vol log: ТДВ с 6 полями, НС, счётчик проверок растёт", ok1 and ok2, out2[:80])
    rc, out = run(vs, "tokens", "est", "--files", "README.md")
    ck("S tokens est: офлайн помечен как оценка", rc == 0 and "оценка" in out, out[:60])

def cmd_selftest(a):
    import contextlib, io as _io, threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    tmp = tempfile.mkdtemp(prefix="qwr_selftest_")
    results = []
    def ck(name, ok, detail="", skip=False):
        results.append((name, ok, detail, skip))
    def mkrepo(name):
        dst = os.path.join(tmp, name)
        os.makedirs(dst)
        for rel in EXPECTED_FILES:
            src = os.path.join(ROOT, rel)
            if os.path.isfile(src):
                t = os.path.join(dst, rel)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copyfile(src, t)
        return dst
    def mkenv(dst, mock=None):
        e = dict(os.environ)
        e["QWR_ROOT"] = dst; e["QWR_NO_SELFTEST"] = "1"
        for k in ("QWR_API_URL", "QWR_REPO", "QWR_TOKEN", "QWR_API"): e.pop(k, None)
        if mock:
            e["QWR_API_URL"] = mock; e["QWR_REPO"] = "test/repo"; e["QWR_TOKEN"] = "dummy"
        return e
    def run(dst, *args, **kw):
        e = kw.get("env") or mkenv(dst)
        r = subprocess.run([sys.executable, os.path.join(dst, "qwr", "bot", "bin", "qwr.py"), *args],
                           capture_output=True, text=True, env=e, cwd=dst)
        return r.returncode, r.stdout.strip()
    def w(dst, rel, body):
        p = os.path.join(dst, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(body)
    def rd(dst, rel):
        p = os.path.join(dst, rel)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    def mkcard(dst, cid, truth="emp", nov="unc", method="прогон", proof=False, ground="abs",
               seed=False, extra="", util="active", data=None):
        body = (f"# {cid}\n\nформулировка: тестовое мета-утверждение {cid}\n"
                f"истина: {truth}\nновизна: {nov}\nметод: {method}\nпольза: {util}\n"
                f"опора: {ground}\nпровенанс: черновик агента selftest {now()}\nверсия: {composite_ver()}\n")
        if proof: body += "\n## Доказательство\n\nписьменное доказательство тестовое\n"
        if seed:
            body += ("посев: да\nпараметр: n\nэталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом\n"
                     "тест: 1e4\nпол: доказано в литературе, ссылка есть\nприз: инвариант ранг:высокий\nсмена предмета: нет\n")
        if truth == "hyp":
            body += ("параметр: n\nэталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом\n"
                     "тест: 1e4\nпол: доказано в литературе, ссылка есть\nприз: инвариант ранг:высокий\nсмена предмета: нет\n")
        body += "\n## Самопроверка\n\nпроверено на сохранённых данных, нарушений нет\n"
        body += "\n## Допущения\n\nнет\n" + extra
        w(dst, f"fixrealm/cards/{cid}.md", body)
        if data:
            w(dst, f"fixrealm/data/{cid}.tsv", data)
        row = f"{cid}\t{truth}\t{nov}\tтест {cid}\t{method}\tfixrealm/cards/{cid}.md\t"
        row += (f"fixrealm/data/{cid}.tsv" if data else "") + f"\t\t{util}\t{composite_ver()}\t{now()}\tselftest\n"
        with open(os.path.join(dst, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f: f.write(row)
    def mkdep(dst, cid, bases, ground):
        with open(os.path.join(dst, "fixrealm", "DEPEND.tsv"), "a", encoding="utf-8") as f:
            f.write(f"{cid}\t{','.join(bases)}\t{ground}\t{now()}\tselftest\n")

    # ================= main sandbox =================
    dst = mkrepo("repo")
    run(dst, "init"); run(dst, "manifest", "--build", "26")
    w(dst, "fixrealm/TERMS.md", "# TERMS\n\n<!--DICT:BEGIN-->\n%s1 тестовый термин\n<!--DICT:END-->\n")
    # --- group A: b25 core preserved (block 0) ---
    rc, out = run(dst, "claim", "--role", "PLN", "--owner", "agentA", "--api", "local")
    ck("A захват 201", rc == 0 and "201" in out, out)
    rc, out = run(dst, "claim", "--role", "PLN", "--owner", "agentB", "--api", "local")
    ck("A второй 422", rc == 1 and "422" in out, out)
    rc, out = run(dst, "card", "--role", "IDE"); ck("A карточка IDE", rc == 0, "")
    rc, out = run(dst, "claim", "--role", "IDE", "--owner", "agentC", "--api", "local")
    ck("A захват IDE 201", rc == 0 and "201" in out, out)
    run(dst, "release", "--role", "IDE", "--owner", "agentC")
    rc, out = run(dst, "slice")
    ck("A срез idle/cards_n/debt_lit", rc == 0 and '"idle"' in out and '"cards_n"' in out and '"debt_lit"' in out, "")
    rc, out = run(dst, "task", "new", "--id", "T9001", "--role", "PLN", "--owner", "agentA",
                  "--block", "A9001-A9010", "--cost", "1e40", "--artifact", "x", "--accept", "y", "--question", "z")
    ck("A 1e40 отклонена", rc == 1 and "декомпозиция" in out, out)
    rc, out = run(dst, "task", "new", "--id", "T9002", "--role", "PLN", "--owner", "agentA",
                  "--block", "A9001-A9010", "--cost", "1e6", "--artifact", "таблица", "--accept", "граница", "--question", "малый случай")
    ck("A под потолком создана", rc == 0, out)
    rc, out = run(dst, "guard", "--role", "WRK", "--owner", "agentA", "--paths", "fixrealm/cards/A9001.md", "--intent", "create", "--task", "T9002")
    ck("A guard без захвата отказывает", rc == 1, out)
    rc, out = run(dst, "dict", "load", "--codes", "%s1")
    ck("A расшифровка %s из TERMS", rc == 0 and "тестовый термин" in out, out)
    rc, out = run(dst, "dict", "load", "--codes", "%c1")
    ck("A слой %c убран: неизвестный код", rc == 1, out)
    rc, out = run(dst, "doctor"); ck("A doctor", rc == 0, out.splitlines()[-1] if out else "")
    rc, out = run(dst, "report", "--role", "WRK", "--owner", "agentA", "--task", "T9002",
                  "--result", "тест", "--shift", "диапазон", "--read", "qwr/bot/GATE.txt",
                  "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    ck("A отчёт<=30, расход, АВТОПОТОЛОК", rc == 0 and "расход токенов" in out and "(оценка)" in out and "АВТОПОТОЛОК" in out, "")
    rc, out = run(dst, "lever", "--line", "РЫЧАГ: СТАТУС"); ck("A рычаг статус", rc == 0 and "debt_chk" in out, "")
    rc, out = run(dst, "lever", "--line", "просто продолжай"); ck("A без РЫЧАГ не приказ", rc == 1, out)
    mkcard(dst, "A9001", truth="prf", nov="knw", proof=True, data="x\n2\n4\n")
    run(dst, "journal", "--text", "этап T9002 фиксирован", "--by", "agentA", "--role", "PLN", "--owner", "agentA")
    rc, out = run(dst, "publish", "--state", "КРАСНО", "--verdict", "ПУБЛИКОВАТЬ"); ck("A красное не пушится", rc == 1, out)
    rc, out = run(dst, "publish", "--state", "ЗЕЛЕНО", "--verdict", "НЕ ПУБЛИКОВАТЬ"); ck("A не публиковать не пушится", rc == 1, out)
    rc, out = run(dst, "publish", "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--api", "local")
    ck("A зелёное пушится и СТОП", rc == 0 and "СТОП" in out, out)
    rc, out = run(dst, "lever", "--line", "РЫЧАГ: ПУБЛИКУЙ"); ck("A рычаг ПУБЛИКУЙ", rc == 0 and "СТОП" in out, out)
    w(dst, "fixrealm/data/chk.tsv", "x\n2\n-3\n")
    rc, out = run(dst, "precheck", "--data", "fixrealm/data/chk.tsv", "--predicate", "x>0")
    ck("A precheck ловит нарушение", rc == 1 and "нарушено 1" in out, out)
    rc, out = run(dst, "precheck", "--data", "fixrealm/data/chk.tsv", "--predicate", "abs(x)>=2")
    ck("A precheck проходит истинное", rc == 0, out)
    rc, out = run(dst, "lint"); ck("A lint чистой песочницы", rc == 0, out)
    w(dst, "fixrealm/cards/A9099.md", "# A9099\nистина: hyp\nновизна: unc\nпольза: x\nверсия: QWR:test\nформула %s4\n")
    rc, out = run(dst, "lint"); ck("A lint ловит плейсхолдер и неполноту", rc == 1 and "плейсхолдер" in out, out)
    os.remove(os.path.join(dst, "fixrealm", "cards", "A9099.md"))
    rc, out = run(dst, "lint"); ck("A lint полной карточки", rc == 0, out)
    run(dst, "index", "md")
    idxmd = rd(dst, "fixrealm/INDEX.md")
    ck("A INDEX.md гиперссылки", "](cards/A9001.md)" in idxmd, "")
    ck("A INDEX.md колонка опора", "| опора |" in idxmd, "")
    rc, out = run(dst, "prior", "--query", "тест"); ck("A prior находит прежние результаты", rc == 0 and "A9001" in out, out)
    rc, out = run(dst, "card-get", "--id", "A9001")
    ck("A card-get доказательство целиком", rc == 0 and "Доказательство" in out, out)
    # 6.1 guard templates: WRK appends trace of OWN task
    run(dst, "claim", "--role", "WRK", "--owner", "agentD", "--task", "T9002")
    rc, out = run(dst, "guard", "--role", "WRK", "--owner", "agentD", "--paths", "qwr/bot/a2a/tasks/T9002.tsv", "--intent", "append", "--task", "T9002")
    ck("8.10 guard разрешает WRK след своей задачи", rc == 0, out)
    rc, out = run(dst, "guard", "--role", "WRK", "--owner", "agentD", "--paths", "qwr/bot/a2a/tasks/T9001.tsv", "--intent", "append", "--task", "T9002")
    ck("6.1 guard чужой след запрещает", rc == 1, out)
    run(dst, "release", "--role", "WRK", "--owner", "agentD", "--task", "T9002")
    # --- group B: block 8 goldens ---
    # B1 fresh repo without fixrealm
    fresh = mkrepo("fresh")
    rc, out = run(fresh, "resume")
    last = out.splitlines()[-1] if out else ""
    ck("8.1 свежий репозиторий: resume каркас+doctor+ДАЛЬШЕ",
       rc == 0 and os.path.isfile(os.path.join(fresh, "fixrealm", "INDEX.tsv")) and "DOCTOR OK" in out and last.startswith("ДАЛЬШЕ:"), last)
    # B2 upload simulation: protocol file changed, manifest old
    p = os.path.join(fresh, "qwr", "bot", "mod", "state.txt")
    open(p, "a", encoding="utf-8").write("\n# uploaded change\n")
    rc, out = run(fresh, "resume")
    last = out.splitlines()[-1] if out else ""
    ck("8.2 имитация Upload file: resume пересобирает и ДАЛЬШЕ без вопроса",
       rc == 0 and "UPDATE" in out and "UPGRADE OK" in out and last.startswith("ДАЛЬШЕ:") and "?" not in last, last)
    # B3 monolith-only upload -> unpack
    mono = "# QWR monolith (test)\n\n"
    for rel in EXPECTED_FILES:
        body = rd(fresh, rel)
        if not body: continue
        lang = "python" if rel.endswith(".py") else "text"
        mono += f"### Файл `{rel}`\n\n" + FENCE + f"{lang}\n{body}" + FENCE + "\n\n"
    only = os.path.join(tmp, "only"); os.makedirs(os.path.join(only, "qwr", "bot", "bin"))
    shutil.copyfile(os.path.join(fresh, "qwr", "bot", "bin", "qwr.py"), os.path.join(only, "qwr", "bot", "bin", "qwr.py"))
    w(only, "QWR_MONOLITH.md", mono)
    rc, out = run(only, "unpack", "--file", "QWR_MONOLITH.md")
    rc2, out2 = run(only, "doctor")
    ck("8.3 загружен только монолит: unpack разворачивает поставку",
       rc == 0 and "UNPACK OK" in out and rc2 == 0, out.splitlines()[0] if out else "")
    # B4 conditional chain A->B->C, refute A
    mkcard(dst, "A9010", truth="emp", data="x\n1\n")
    mkcard(dst, "A9011", truth="hyp", ground="cnd")
    mkcard(dst, "A9012", truth="hyp", ground="cnd")
    run(dst, "depend", "add", "--id", "A9011", "--base", "A9010", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    run(dst, "depend", "add", "--id", "A9012", "--base", "A9011", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    w(dst, "fixrealm/data/V9010.md", "# V9010\nвладелец: agentCHK\n\nконтрпример к A9010: при x=0 утверждение нарушается, проверка закрыта\n")
    rc, out = run(dst, "cascade", "--id", "A9010", "--verdict", "ref", "--by", "selftest", "--reason", "контрпример тестовый", "--role", "PLN", "--owner", "agentA")
    rows = {}
    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\t")
        if c: rows[c[0]] = c
    casc = [f for f in os.listdir(os.path.join(dst, "fixrealm", "data")) if f.startswith("CASCADE-")]
    ck("8.4 каскад ref: ann у B и C, строки INDEX, CASCADE",
       rc == 0 and rows.get("A9011", [""] * 2)[1] == "ann" and rows.get("A9012", [""] * 2)[1] == "ann" and bool(casc), out)
    # B5 conditional result contradicts proven card
    mkcard(dst, "A9013", truth="prf", proof=True, data="x\n2\n-3\n")
    w(dst, "fixrealm/data/V9013.md", f"# V9013\nвладелец: agentCHK\n\nпроверка A9013 закрыта другим агентом\n")
    mkcard(dst, "A9014", truth="hyp", ground="cnd")
    mkdep(dst, "A9014", ["A9010"], "cnd")
    rc, out = run(dst, "precheck", "--against", "A9013", "--id", "A9014", "--predicate", "x<0", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    rows = {}
    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\t")
        if c: rows[c[0]] = c
    ck("8.5 противоречие с доказанной: A получает ref, каскад",
       rc == 1 and "КОНФЛИКТ" in out and rows.get("A9014", [""] * 2)[1] == "ref", out.splitlines()[0] if out else "")
    # B6 A proven -> dependents abs
    mkcard(dst, "A9015", truth="emp", data="x\n1\n")
    mkcard(dst, "A9016", truth="hyp", ground="cnd")
    run(dst, "depend", "add", "--id", "A9016", "--base", "A9015", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    cp = os.path.join(dst, "fixrealm", "cards", "A9015.md")
    open(cp, "a", encoding="utf-8").write("\n## Доказательство\n\nписьменное доказательство тестовое\n")
    w(dst, "fixrealm/data/V9015.md", "# V9015\nвладелец: agentCHK\n\nпроверка A9015 закрыта другим агентом, доказательство проверено\n")
    with open(os.path.join(dst, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"A9015\tprf\tunc\tтест A9015\tпрогон\tfixrealm/cards/A9015.md\tfixrealm/data/A9015.tsv\t\tactive\t{composite_ver()}\t{now()}\tselftest\n")
    rc, out = run(dst, "cascade", "--id", "A9015", "--verdict", "prf", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    dep = {}
    for line in rd(dst, "fixrealm/DEPEND.tsv").splitlines()[1:]:
        c = line.split("\t")
        if c: dep[c[0]] = c
    ck("8.6 A доказана: dependents переходят в abs", rc == 0 and dep.get("A9016", [""] * 3)[2] == "abs", out)
    # B9 descent recipe without completeness -> lint refuses
    mkcard(dst, "A9018", truth="emp", method="спуск по параметру", data="x\n1\n",
           extra="канон: одна форма\nмера: убывает\nграница: 10\nвырожденные: нулевой шаг проверен\n")
    rc, out = run(dst, "lint")
    ck("8.9 рецепт спуска без полноты: lint отказывает", rc == 1 and "полнота" in out, out)
    os.remove(os.path.join(dst, "fixrealm", "cards", "A9018.md"))
    os.remove(os.path.join(dst, "fixrealm", "data", "A9018.tsv"))
    _ip = os.path.join(dst, "fixrealm", "INDEX.tsv")
    _lines = [l for l in open(_ip, encoding="utf-8").read().splitlines() if not l.startswith("A9018\t")]
    open(_ip, "w", encoding="utf-8").write("\n".join(_lines) + "\n")
    # B11 secret in diff blocks push (git repo)
    depg = {}
    for line in rd(dst, "fixrealm/DEPEND.tsv").splitlines()[1:]:
        c = line.split("\t")
        if len(c) >= 3: depg[c[0]] = c[2]
    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\t")
        if len(c) < 3: continue
        cp = os.path.join(dst, "fixrealm", "cards", c[0] + ".md")
        if os.path.isfile(cp):
            t = open(cp, encoding="utf-8").read()
            t = re.sub(r"истина: \w+", "истина: " + c[1], t)
            t = re.sub(r"новизна: \w+", "новизна: " + c[2], t)
            t = re.sub(r"опора: \w+", "опора: " + depg.get(c[0], "abs"), t)
            open(cp, "w", encoding="utf-8").write(t)
    run(dst, "index", "md")
    has_git = shutil.which("git") is not None
    git_ok, git_reason = _git_supports_b() if has_git else (False, "git отсутствует")
    if has_git and git_ok:
        def g(*args): subprocess.run(["git", *args], cwd=dst, capture_output=True, text=True)
        g("init", "-b", "main", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
        bare = os.path.join(tmp, "remote.git"); subprocess.run(["git", "init", "--bare", "-q", bare])
        g("remote", "add", "origin", bare); g("add", "-A"); g("commit", "-q", "-m", "base"); g("push", "-q", "origin", "main")
        w(dst, "fixrealm/data/merge.txt", "x")
        rc, out = run(dst, "merge", "--remote", "origin")
        ck("A слияние в main fast-forward без force", rc == 0 and "MERGE OK main" in out, out)
        w(dst, "fixrealm/data/leak.txt", "token ghp_" + "A" * 30 + "\n")
        rc, out = run(dst, "merge", "--remote", "origin")
        ck("8.11 секрет в диффе блокирует пуш", rc == 1 and "секрет" in out, out)
        os.remove(os.path.join(dst, "fixrealm/data/leak.txt"))
        # 22.5 monolith never committed
        w(dst, "QWR_v1.1_MONOLITH.md", "# НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ\n")
        run(dst, "merge", "--remote", "origin")
        tracked = subprocess.run(["git", "ls-files"], cwd=dst, capture_output=True, text=True).stdout
        ck("22.5 монолит не коммитится (.gitignore)", "MONOLITH" not in tracked, "")
        # P1-24: токен не попадает в argv git (передаётся через GIT_CONFIG env)
        wrap = os.path.join(tmp, "binwrap"); os.makedirs(wrap, exist_ok=True)
        logf = os.path.join(tmp, "argv.log"); realgit = shutil.which("git")
        w(wrap, "git", f"#!/bin/sh\necho \"$@\" >> {logf}\nexec {realgit} \"$@\"\n")
        os.chmod(os.path.join(wrap, "git"), 0o755)
        tk24 = "ghp_" + "B" * 30
        env24 = mkenv(dst); env24["PATH"] = wrap + os.pathsep + env24.get("PATH", ""); env24["QWR_TOKEN"] = tk24
        run(dst, "merge", "--remote", "origin", "--api", "github", env=env24)
        argvlog = open(logf, encoding="utf-8").read() if os.path.isfile(logf) else ""
        b6424 = base64.b64encode(f"x-access-token:{tk24}".encode()).decode()
        ck("P1-24 токен не в argv git (GIT_CONFIG env)", b6424 not in argvlog and tk24 not in argvlog, argvlog[:80])
        # P1-25: исключение анализ-файла на unborn-ветке (git rm --cached, не reset HEAD)
        ub = os.path.join(tmp, "unborn"); shutil.copytree(dst, ub)
        shutil.rmtree(os.path.join(ub, ".git"), ignore_errors=True)
        wrap25 = os.path.join(tmp, "wrap25"); os.makedirs(wrap25, exist_ok=True)
        w(wrap25, "git", f'#!/bin/sh\ncase "$*" in *"reset"*"HEAD"*) exit 1;; esac\nexec {shutil.which("git")} "$@"\n')
        os.chmod(os.path.join(wrap25, "git"), 0o755)
        env25 = mkenv(ub); env25["PATH"] = wrap25 + os.pathsep + env25.get("PATH", "")
        def gu(*args): subprocess.run(["git", *args], cwd=ub, capture_output=True, text=True, env=env25)
        gu("init", "-b", "main", "-q"); gu("config", "user.email", "t@t"); gu("config", "user.name", "t")
        bare2 = os.path.join(tmp, "remote2.git"); subprocess.run(["git", "init", "--bare", "-q", bare2])
        gu("remote", "add", "origin", bare2)
        w(ub, "QWR_v1.1_MONOLITH.md", "# НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ\n")
        gu("add", "-f", "QWR_v1.1_MONOLITH.md")
        run(ub, "merge", "--remote", "origin", env=env25)
        tr_ub = subprocess.run(["git", "ls-files"], cwd=ub, capture_output=True, text=True, env=env25).stdout
        ck("P1-25 исключение анализа на unborn-ветке (git rm --cached)", "MONOLITH" not in tr_ub, tr_ub[:80])
    else:
        ck("A слияние в main fast-forward без force", True, f"SKIP: {git_reason}", skip=True)
        ck("8.11 секрет в диффе блокирует пуш", True, f"SKIP: {git_reason}", skip=True)
        ck("22.5 монолит не коммитится (.gitignore)", True, f"SKIP: {git_reason}", skip=True)
        ck("P1-24 токен не в argv git (GIT_CONFIG env)", True, f"SKIP: {git_reason}", skip=True)
        ck("P1-25 исключение анализа на unborn-ветке (git rm --cached)", True, f"SKIP: {git_reason}", skip=True)
    # --- group C: 11.7 seed goldens ---
    seedrepo = mkrepo("seed"); run(seedrepo, "init"); run(seedrepo, "manifest", "--build", "26")
    w(seedrepo, "fixrealm/data/ET.tsv", "x\n2\n-4\n")
    base_seed = ("посев: да\nпараметр: n\nэталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом\n"
                 "тест: 1e4\nпол: доказано в литературе, ссылка есть\nприз: инвариант ранг:высокий\nсмена предмета: нет\n")
    def seedcard(cid, fields, truth="opn"):
        body = (f"# {cid}\n\nформулировка: посев {cid}\nистина: {truth}\nновизна: unc\nметод: посев\n"
                f"польза: active\nопора: abs\nпровенанс: черновик агента selftest {now()}\nверсия: {composite_ver()}\n"
                + fields + "\n## Допущения\n\nнет\n")
        w(seedrepo, f"fixrealm/cards/{cid}.md", body)
        with open(os.path.join(seedrepo, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
            f.write(f"{cid}\t{truth}\tunc\tпосев {cid}\tпосев\tfixrealm/cards/{cid}.md\t\t\tactive\t{composite_ver()}\t{now()}\tselftest\n")
    seedcard("A9020", base_seed.replace("параметр: n\n", ""))
    rc, out = run(seedrepo, "lint"); ck("11.7 посев без параметра отклонён", rc == 1 and "параметр" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9020.md"))
    seedcard("A9021", base_seed.replace("эталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом\n", ""))
    rc, out = run(seedrepo, "lint"); ck("11.7 посев без эталона отклонён", rc == 1 and "эталон" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9021.md"))
    seedcard("A9022", base_seed.replace("эталон: fixrealm/data/ET.tsv источник: ручной счёт с рецептом",
                                      "эталон: fixrealm/data/A9022.tsv источник: свой прогон"))
    w(seedrepo, "fixrealm/data/A9022.tsv", "x\n2\n")
    rc, out = run(seedrepo, "lint"); ck("11.7 эталон=свой прогон отклонён", rc == 1 and "эталон" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9022.md"))
    seedcard("A9023", base_seed.replace("пол: доказано в литературе, ссылка есть", "пол: долг LIT"))
    run(seedrepo, "claim", "--role", "PLN", "--owner", "s1")
    rc, out = run(seedrepo, "task", "new", "--id", "T9020", "--role", "PLN", "--owner", "s1",
                  "--block", "A9023-A9023", "--cost", "1e6", "--artifact", "таблица", "--accept", "граница",
                  "--question", "большой перебор", "--card", "A9023")
    ck("11.7 пол долг LIT: большой перебор запрещён", rc == 1 and "LIT" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9023.md"))
    seedcard("A9024", base_seed.replace("приз: инвариант ранг:высокий", "приз: диапазон ранг:низший"))
    rc, out = run(seedrepo, "lint"); ck("11.7 приз диапазон на классике без нового вопроса отклонён", rc == 1 and "приз" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9024.md"))
    seedcard("A9025", base_seed.replace("смена предмета: нет\n", ""))
    rc, out = run(seedrepo, "lint"); ck("11.7 необъявленная смена предмета помечена", rc == 1 and "смена предмета" in out, out)
    os.remove(os.path.join(seedrepo, "fixrealm", "cards", "A9025.md"))
    w(seedrepo, "fixrealm/data/own.tsv", "x\n5\n6\n")
    rc, out = run(seedrepo, "precheck", "--data", "fixrealm/data/own.tsv", "--etalon", "fixrealm/data/ET.tsv", "--predicate", "x>0")
    ck("11.7 precheck: расхождение с эталоном при чистых своих данных", rc == 1 and "ЭТАЛОН" in out, out)
    # --- group D: 12.7 understanding — fork choice per state ---
    fr = mkrepo("fork"); run(fr, "init"); run(fr, "manifest", "--build", "26")
    def fork_case(name, setup, expect):
        d2 = mkrepo("fork_" + name); run(d2, "init"); run(d2, "manifest", "--build", "26")
        setup(d2)
        rc, out = run(d2, "resume")
        last = out.splitlines()[-1] if out else ""
        ck("12.7 развилка: " + name, rc == 0 and last.startswith("ДАЛЬШЕ: " + expect), last)
    def s_chk(d2):
        mkcard(d2, "A9030", truth="emp", extra="ожидает: CHK\n")
        run(d2, "lint")
    fork_case("CHK при долге проверки", s_chk, "CHK")
    def s_lit(d2):
        mkcard(d2, "A0031", truth="emp", nov="unc")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9030", "--role", "PLN", "--owner", "x", "--block", "A9040-A9041",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")
    fork_case("LIT раньше WRK при debt_lit", s_lit, "LIT")
    def s_pln(d2):
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "branch", "new", "--point", "P1", "--card", "A9032", "--question", "q", "--by", "x", "--role", "PLN", "--owner", "x")
        run(d2, "branch", "new", "--point", "C1", "--parent", "P1", "--question", "q1", "--status", "done", "--by", "x", "--role", "PLN", "--owner", "x")
        run(d2, "release", "--role", "PLN", "--owner", "x")
    fork_case("PLN при return_due", s_pln, "PLN")
    def s_aud(d2):
        mkcard(d2, "A9033", truth="emp")
        cp = os.path.join(d2, "fixrealm", "cards", "A9033.md")
        txt = open(cp, encoding="utf-8").read().replace("истина: emp", "истина: hyp")
        open(cp, "w", encoding="utf-8").write(txt)
        run(d2, "index", "check")
    fork_case("AUD при drift", s_aud, "AUD")
    def s_eur(d2):
        mkcard(d2, "A9034", truth="opn", nov="knw")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9031", "--role", "PLN", "--owner", "x", "--block", "A9042-A9043",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")
    fork_case("EUR при khi<12 и открытых вопросах", s_eur, "EUR")
    def s_wrk(d2):
        mkcard(d2, "A9035", truth="emp", nov="knw")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9032", "--role", "PLN", "--owner", "x", "--block", "A9044-A9045",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")
    fork_case("WRK при ready", s_wrk, "WRK")
    def s_syn(d2):
        for i in range(8):
            mkcard(d2, f"A905{i}", truth="emp", nov="knw")
    fork_case("SYN при cards_n>=8", s_syn, "SYN")
    fork_case("IDE при idle", lambda d2: None, "IDE")
    def s_busy(d2):
        mkcard(d2, "A9036", truth="emp", nov="unc")
        run(d2, "claim", "--role", "LIT", "--owner", "busy")
    fork_case("занятая роль пропускается (отказ захвата)", s_busy, "ОТЧЁТ")
    # missing module -> release/report/exit, no guessing
    mm = mkrepo("missmod"); run(mm, "init"); run(mm, "manifest", "--build", "26")
    os.rename(os.path.join(mm, "qwr", "bot", "mod", "push.txt"), os.path.join(mm, "qwr", "bot", "mod", "push.bak"))
    rc, out = run(mm, "resume")
    last = out.splitlines()[-1] if out else ""
    ck("12.7 отсутствие модуля: blk и выход, не догадки", rc == 1 and "blk" in last, last)
    os.rename(os.path.join(mm, "qwr", "bot", "mod", "push.bak"), os.path.join(mm, "qwr", "bot", "mod", "push.txt"))
    rc, out = run(mm, "flow"); ck("12.4 flow графа OK", rc == 0 and "FLOW OK" in out, out)
    rc, out = run(mm, "decompile", "--file", "qwr/bot/mod/state.txt")
    ck("12.3 decompile русский вид", rc == 0 and "Подпрограмма" in out and "Если" in out, "")
    # --- group E: 17.12 auto-ceiling goldens ---
    cr = mkrepo("ceil"); run(cr, "init"); run(cr, "manifest", "--build", "26")
    run(cr, "claim", "--role", "PLN", "--owner", "c1")
    run(cr, "task", "new", "--id", "T9100", "--role", "PLN", "--owner", "c1", "--block", "A9100-A9110",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9100")
    big = "x\n" + "\n".join(str(i) for i in range(200)) + "\n"
    filler = "\n\nпересказ: " + "слово " * 4000
    for cid in ("A9100", "A9101", "A9102"):
        mkcard(cr, cid, truth="emp", nov="knw", data=big, extra=filler)
    rc, out = run(cr, "budget", "--task", "T9100")
    bj = json.loads(out) if out.startswith("{") else {}
    ck("17.12 дефицит вычислен со списком файлов", bj.get("deficit", 0) > 0 and len(bj.get("files", [])) >= 3, out[:100])
    rc, out = run(cr, "ceiling", "auto", "--task", "T9100", "--trigger", "deficit", "--by", "c1", "--expected", "полное чтение оснований", "--role", "PLN", "--owner", "c1")
    ck("17.12 поднятие выдано x1->x2", rc == 0 and "АВТОПОТОЛОК" in out and "x2" in out, out)
    rc, out = run(cr, "ceiling", "auto", "--task", "T9100", "--trigger", "deficit", "--by", "c1", "--role", "PLN", "--owner", "c1")
    ck("17.12 второе поднятие в том же этапе отклонено", rc == 1 and "второе поднятие" in out, out)
    run(cr, "task", "new", "--id", "T9101", "--role", "PLN", "--owner", "c1", "--block", "A9190-A9191",
        "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9101")
    rc, out = run(cr, "ceiling", "auto", "--task", "T9101", "--trigger", "deficit", "--by", "c1", "--role", "PLN", "--owner", "c1")
    ck("17.12 дефицит без списка файлов отклонён", rc == 1, out)
    rc, out = run(cr, "ceiling", "set", "--key", "gate", "--value", "9000", "--by", "owner", "--reason", "тест", "--role", "PLN", "--owner", "c1")
    ck("17.12 жёсткий потолок рычагом не поднять", rc == 1 and "жёсткий" in out, out)
    rc, out = run(cr, "lever", "--line", "РЫЧАГ: ПРОТОКОЛ правка", "--source", "auto")
    ck("17.12 auto-источник на HUMAN-ONLY отклонён", rc == 1 and "подделка" in out, out)
    rc, out = run(cr, "report", "--role", "WRK", "--owner", "c1", "--task", "T9100", "--result", "тест", "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    ck("17.12 отчёт содержит строку АВТОПОТОЛОК", rc == 0 and "АВТОПОТОЛОК:" in out and "CEIL-" in out, "")
    rc, out = run(cr, "ceiling", "close", "--task", "T9100", "--spent", "15000", "--shift", "no", "--by", "c1", "--role", "PLN", "--owner", "c1")
    ck("17.9 факт записан, поднятие без сдвига", rc == 0, out)
    run(cr, "task", "new", "--id", "T9102", "--role", "PLN", "--owner", "c1", "--block", "A9100-A9110",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q2", "--branch", "B9100")
    rc, out = run(cr, "ceiling", "auto", "--task", "T9102", "--trigger", "deficit", "--by", "c1", "--role", "PLN", "--owner", "c1")
    ck("17.12 поднятие после безсдвигового этапа отклонено", rc == 1, out)
    # no-shift series ban
    ns = mkrepo("noshift"); run(ns, "init"); run(ns, "manifest", "--build", "26")
    run(ns, "claim", "--role", "PLN", "--owner", "n1")
    run(ns, "task", "new", "--id", "T9200", "--role", "PLN", "--owner", "n1", "--block", "A9200-A9210",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9200")
    tp = os.path.join(ns, "qwr", "bot", "a2a", "tasks", "T9200.tsv")
    with open(tp, "a", encoding="utf-8") as f:
        for i in range(2):
            f.write(f"{now()}\tn1\tdone\tshift:none этап {i}\n")
    mkcard(ns, "A9200", truth="emp", nov="knw", data=big, extra=filler)
    rc, out = run(ns, "ceiling", "auto", "--task", "T9200", "--trigger", "deficit", "--by", "n1", "--role", "PLN", "--owner", "n1")
    ck("17.12 серия без сдвига: поднятие отклонено", rc == 1 and "серия" in out, out)
    # ВЫКЛ persists across sessions
    run(cr, "lever", "--line", "РЫЧАГ: АВТОПОТОЛОК ВЫКЛ")
    rc, out = run(cr, "ceiling", "auto", "--task", "T9102", "--trigger", "deficit", "--by", "c1", "--role", "PLN", "--owner", "c1")
    ck("17.12 ВЫКЛ соблюдается в новой сессии", rc == 1 and "ВЫКЛ" in out, out)
    run(cr, "lever", "--line", "РЫЧАГ: АВТОПОТОЛОК ВКЛ")
    rc, out = run(cr, "ceiling", "md")
    ck("17.10 CEILING.md генерируется", rc == 0 and os.path.isfile(os.path.join(cr, "fixrealm", "CEILING.md")), out)
    # --- group F: 19.5 mock-API github ---
    STORE = {}
    def _sha(b): return hashlib.sha1(b).hexdigest()
    class MockHandler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def _send(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def _path(self):
            m = re.match(r"^/repos/[^/]+/[^/]+/contents/(.*)$", self.path)
            return m.group(1).rstrip("/") if m else None
        def do_GET(self):
            p = self._path()
            if p is None: return self._send(404, {})
            if p in STORE:
                e = STORE[p]
                return self._send(200, {"name": p.split("/")[-1], "path": p, "sha": e["sha"],
                                        "content": base64.b64encode(e["content"]).decode(), "encoding": "base64"})
            pref = p + "/"; seen = set(); out = []
            for k, v in STORE.items():
                if k.startswith(pref):
                    nm = k[len(pref):].split("/")[0]
                    if nm not in seen:
                        seen.add(nm); out.append({"name": nm, "path": k, "type": "file", "sha": v["sha"]})
            if out: return self._send(200, out)
            return self._send(404, {})
        def do_PUT(self):
            p = self._path(); n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            raw = base64.b64decode(body.get("content", ""))
            if p in STORE:
                if not body.get("sha"): return self._send(422, {"message": "sha required"})
                if body["sha"] != STORE[p]["sha"]: return self._send(409, {"message": "sha mismatch"})
                STORE[p] = {"content": raw, "sha": _sha(raw)}
                return self._send(200, {"content": {"path": p, "sha": STORE[p]["sha"]}})
            STORE[p] = {"content": raw, "sha": _sha(raw)}
            return self._send(201, {"content": {"path": p, "sha": STORE[p]["sha"]}})
        def do_DELETE(self):
            p = self._path(); n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            if p not in STORE: return self._send(404, {})
            if body.get("sha") != STORE[p]["sha"]: return self._send(409, {"message": "sha mismatch"})
            del STORE[p]; return self._send(200, {})
    srv = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mockurl = f"http://127.0.0.1:{srv.server_address[1]}"
    gh = mkrepo("github"); run(gh, "init"); run(gh, "manifest", "--build", "26")
    genv = mkenv(gh, mockurl)
    rc, out = run(gh, "claim", "--role", "PLN", "--owner", "agentA", "--api", "github", env=genv)
    mirror = os.path.isfile(os.path.join(gh, "qwr", "bot", "a2a", "locks", "PLN.json"))
    ck("19.5 github захват 201 + локальное зеркало", rc == 0 and out == "201" and mirror, out)
    rc, out = run(gh, "claim", "--role", "PLN", "--owner", "agentB", "--api", "github", env=genv)
    ck("19.5 github второй 422", rc == 1 and "422" in out, out)
    rc, out = run(gh, "guard", "--role", "PLN", "--owner", "agentB", "--paths", "fixrealm/INDEX.tsv", "--intent", "append", env=genv)
    ck("19.5 guard без захвата отказывает", rc == 1, out)
    rc, out = run(gh, "slice", "--api", "github", env=genv)
    sl = json.loads(out) if out.startswith("{") else {}
    ck("19.5 slice github agents=1 удалённо", sl.get("agents") == 1 and sl.get("lock_src") == "github", out[:80])
    rc, out = run(gh, "release", "--role", "PLN", "--owner", "agentA", "--api", "github", env=genv)
    ck("19.5 github release DELETE+sha", rc == 0 and "qwr/bot/a2a/locks/PLN.json" not in STORE, out)
    oldts = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw = json.dumps({"role": "EUR", "owner": "ghost", "task": "", "born_at": oldts, "epoch": 1}).encode()
    STORE["qwr/bot/a2a/locks/EUR.json"] = {"content": raw, "sha": _sha(raw)}
    rc, out = run(gh, "claim", "--role", "EUR", "--owner", "agentC", "--api", "github", env=genv)
    lock = json.loads(STORE["qwr/bot/a2a/locks/EUR.json"]["content"])
    ck("19.5 github снятие брошенного эпоха+1", rc == 0 and "201" in out and lock.get("epoch") == 2, out)
    run(gh, "release", "--role", "EUR", "--owner", "agentC", "--api", "github", env=genv)
    for role, own in [("PLN", "a1"), ("WRK", "a2"), ("EUR", "a3")]:
        run(gh, "claim", "--role", role, "--owner", own, "--api", "github", env=genv)
    rc, out = run(gh, "claim", "--role", "CHK", "--owner", "a4", "--api", "github", env=genv)
    ck("19.5 github лимит трёх агентов", rc == 1 and "лимит" in out, out)
    # P1-23: guard читает удалённый замок (зеркала нет); release не-dict отказывает
    rawx = json.dumps({"role": "PLN", "owner": "agentX", "task": "", "born_at": now(), "epoch": 1}).encode()
    STORE["qwr/bot/a2a/locks/PLN.json"] = {"content": rawx, "sha": _sha(rawx)}
    _lpx = os.path.join(gh, "qwr", "bot", "a2a", "locks", "PLN.json")
    if os.path.isfile(_lpx): os.remove(_lpx)
    rc, out = run(gh, "guard", "--role", "PLN", "--owner", "agentX", "--paths", "fixrealm/INDEX.tsv",
        "--intent", "append", "--api", "github", env=genv)
    ck("P1-23 guard читает удалённый замок без зеркала", rc == 0, out)
    STORE["qwr/bot/a2a/locks/IDE.json"] = {"content": b"[1,2,3]", "sha": _sha(b"[1,2,3]")}
    rc, out = run(gh, "release", "--role", "IDE", "--owner", "agentY", "--api", "github", env=genv)
    ck("P1-23 release github не-dict отказывает", rc == 1 and "не dict" in out, out)
    srv.shutdown()
    # --- group G: 20/22/23/15/24 extras ---
    rc, out = run(dst, "prior", "--truth", "ann")
    ck("22.4 prior фильтры и ann скрыт", rc == 0 and "A9011" not in out, out)
    rc, out = run(dst, "prior", "--truth", "ann", "--show-ann")
    ck("22.4 prior --show-ann показывает ann", rc == 0 and "A9011" in out, out)
    rc, out = run(dst, "cost", "--task", "T9002", "--ops", "2e6", "--sec", "5", "--tokens", "1000", "--by", "agentD", "--role", "PLN", "--owner", "agentA")
    ck("23.1 COST факт с расхождением", rc == 0 and "COST-" in out and "расхождение 2.0" in out, out)
    rc, out = run(dst, "cost", "stats", "--branch", "T9002")
    ck("23.2 статистика калибровки", rc == 0 and "avg_ratio" in out, out)
    # park idempotent (6.8)
    pk = mkrepo("park"); run(pk, "init"); run(pk, "manifest", "--build", "26")
    run(pk, "claim", "--role", "PLN", "--owner", "p1")
    run(pk, "task", "new", "--id", "T9300", "--role", "PLN", "--owner", "p1", "--block", "A9300-A9310",
        "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9300")
    tp = os.path.join(pk, "qwr", "bot", "a2a", "tasks", "T9300.tsv")
    with open(tp, "a", encoding="utf-8") as f:
        for i in range(3): f.write(f"{now()}\tp1\tdone\tshift:none {i}\n")
    run(pk, "park", "check"); run(pk, "park", "check")
    n_park = sum(1 for l in rd(pk, "qwr/bot/a2a/park.tsv").splitlines()[1:] if l.startswith("B9300\tpark"))
    ck("6.8 park check идемпотентен", n_park == 1, str(n_park))
    # intake (15.11)
    ir = mkrepo("intake"); run(ir, "init"); run(ir, "manifest", "--build", "26")
    run(ir, "claim", "--role", "PLN", "--owner", "agentI")
    fixture = ("# Нейтральный фикстурный источник\n\n"
               "## Определение\n\nопределение: тестовый объект есть пара чисел.\n\n"
               "## Лемма 1\n\nлемма: сумма компонент чётна. доказательство источника: по определению.\n\n"
               "## Таблица 1\n\nx\ty\n2\t4\n3\t9\n\n"
               "## Формула\n\nформула: a_{1} + b^{2} = c\n\n"
               "## Код\n\n" + FENCE + "\nprint(1)\n" + FENCE + "\n\n"
               "## Открытый вопрос\n\nоткрытый вопрос: верно ли обобщение?\n")
    w(ir, "source.md", fixture)
    rc, out = run(ir, "intake", "--source", "source.md", "--repo", "test/repo", "--role", "PLN", "--owner", "agentI")
    drafts = sorted(f for f in os.listdir(os.path.join(ir, "fixrealm", "data")) if re.fullmatch(r"INTAKE-\d+\.tsv", f))
    body = rd(ir, f"fixrealm/data/{drafts[0]}") if drafts else ""
    lemma_row = next((l for l in body.splitlines() if "\tlemma\t" in l), "")
    ck("15.11 intake черновик, лемма emp не prf", rc == 0 and bool(drafts) and "\temp\t" in lemma_row and "\tprf\t" not in lemma_row, out)
    rc, out = run(ir, "intake", "--source", "source.md", "--repo", "test/repo", "--role", "PLN", "--owner", "agentI")
    ck("15.5 повторный импорт того же sha идемпотентен", rc == 0 and "IDEMPOTENT" in out, out)
    rc, out = run(ir, "guard", "--role", "WRK", "--owner", "x", "--paths", "source.md", "--intent", "write")
    ck("15.5 источник только чтение для всех ролей", rc == 1 and "только чтение" in out, out)
    # migrate heritage (24.5)
    mg = mkrepo("migrate"); run(mg, "init"); run(mg, "manifest", "--build", "26")
    w(mg, "fixrealm/TERMS.md", "# TERMS\n\n<!--DICT:BEGIN-->\n%s1 тестовый термин\n<!--DICT:END-->\n")
    w(mg, "fixrealm/cards/A0107.md", "# A0107\n\nформулировка: наследие %s1\nистина: emp\nновизна: unc\nметод: прогон\nпольза: active\nверсия: QWR:old\n")
    with open(os.path.join(mg, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"A0107\temp\tunc\tнаследие\tпрогон\tfixrealm/cards/A0107.md\t\t\tactive\tQWR:old\t{now()}\told\n")
    rc, out = run(mg, "migrate")
    txt = rd(mg, "fixrealm/cards/A0107.md")
    ck("24.5 миграция: %s расшифрован, опора добавлена", rc == 0 and "%s1" not in txt and "тестовый термин" in txt and "опора: abs" in txt, out)
    # slice drift cache (22.2)
    ck("22.2 кэш дрейфа существует после lint", os.path.isfile(os.path.join(dst, "qwr", "bot", "a2a", "cache.json")), "")
    # branch return golden (8.8) in fork sandbox style
    br = mkrepo("branch"); run(br, "init"); run(br, "manifest", "--build", "26")
    run(br, "claim", "--role", "PLN", "--owner", "x")
    run(br, "branch", "new", "--point", "B1", "--card", "A9060", "--question", "корневой вопрос", "--by", "x", "--role", "PLN", "--owner", "x")
    run(br, "branch", "new", "--point", "B2", "--parent", "B1", "--question", "ветка 1", "--by", "x", "--role", "PLN", "--owner", "x")
    run(br, "branch", "new", "--point", "B3", "--parent", "B1", "--question", "ветка 2", "--by", "x", "--role", "PLN", "--owner", "x")
    rc, out = run(br, "branch", "return", "--point", "B1", "--angle", "инверсия", "--by", "x", "--role", "PLN", "--owner", "x")
    ck("8.8 возврат до закрытия детей отклонён", rc == 1, out)
    run(br, "branch", "new", "--point", "B2", "--parent", "B1", "--question", "ветка 1", "--status", "done", "--by", "x", "--role", "PLN", "--owner", "x")
    run(br, "branch", "new", "--point", "B3", "--parent", "B1", "--question", "ветка 2", "--status", "park", "--by", "x", "--role", "PLN", "--owner", "x")
    rc, out = run(br, "branch", "list")
    ck("8.8 return_due>0 после закрытия детей", "return_due: B1" in out, out)
    rc, out = run(br, "branch", "return", "--point", "B1", "--angle", "новый оператор: инверсия условия", "--by", "x", "--role", "PLN", "--owner", "x")
    ck("8.8 возврат обработан с новым оператором", rc == 0 and "возврат B1" in out, out)
    rc, out = run(br, "branch", "return", "--point", "B1", "--by", "x", "--role", "PLN", "--owner", "x")
    ck("8.8 возврат без нового угла отклонён", rc == 1, out)
    # depth limit: B1=1, B2=2, D1=3, D2=4, D3=5 -> refused
    run(br, "branch", "new", "--point", "D1", "--parent", "B2", "--question", "q", "--by", "x", "--role", "PLN", "--owner", "x")
    run(br, "branch", "new", "--point", "D2", "--parent", "D1", "--question", "q", "--by", "x", "--role", "PLN", "--owner", "x")
    rc, out = run(br, "branch", "new", "--point", "D3", "--parent", "D2", "--question", "q", "--by", "x", "--role", "PLN", "--owner", "x")
    ck("8.8 лимит глубины ветвления соблюдается", rc == 1 and "глубина" in out, out)
    # resume last line + no human question on corrupted protocol
    co = mkrepo("corrupt"); run(co, "init"); run(co, "manifest", "--build", "26")
    os.remove(os.path.join(co, "qwr", "bot", "mod", "state.txt"))
    rc, out = run(co, "resume")
    ck("1.1 CORRUPT: отчёт и выход, не обновление", rc == 1 and "CORRUPT" in out and "blk" in out, out.splitlines()[0] if out else "")
    C = argparse.Namespace(ck=ck, mkcard=mkcard, mkrepo=mkrepo, rd=rd, run=run,
                           w=w, tmp=tmp, mkdep=mkdep, mkenv=mkenv,
                           has_git=has_git, git_ok=git_ok, git_reason=git_reason)
    _st_group_P(C)
    _st_group_Q(C)
    _st_group_R(C)
    _st_group_V(C)
    _st_group_S(C)
    allok = True
    quiet = getattr(a, "quiet", False)
    npass = nfail = nskip = 0
    for name, ok, detail, skip in results:
        tag = "SKIP" if skip else ("PASS" if ok else "FAIL")
        if skip: nskip += 1
        elif ok: npass += 1
        else: nfail += 1
        if not quiet or tag == "FAIL": print(f"{tag}\t{name}\t{detail}")
        allok = allok and (ok or skip)
    print(f"SELFTEST {'OK' if allok else 'FAIL'}: {npass} PASS, {nfail} FAIL, {nskip} SKIP")
    return 0 if allok else 1

# ---------- publish / merge to main ----------
def cmd_merge(a):
    rc = _publish_gate(a)
    if rc: return rc
    tok = os.environ.get("QWR_TOKEN")
    genv = dict(os.environ)
    if tok and getattr(a, "api", "local") == "github":
        auth = "Authorization: Basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
        genv["GIT_CONFIG_COUNT"] = "1"; genv["GIT_CONFIG_KEY_0"] = "http.extraheader"; genv["GIT_CONFIG_VALUE_0"] = auth
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, env=genv)
    remote = getattr(a, "remote", None) or "origin"
    # 22.5: analysis artifacts never enter the live repo
    gi = os.path.join(ROOT, ".gitignore")
    glines = read(gi).splitlines() if os.path.isfile(gi) else []
    for pat in ANALYSIS_PATTERNS + ["qwr/quarantine/", "__pycache__/"]:
        if pat not in glines: glines.append(pat)
    write(gi, "\n".join(glines) + "\n")
    git("add", "-A")
    staged = git("diff", "--cached", "--name-only").stdout.splitlines()
    import fnmatch as _fn
    excluded = [f for f in staged if any(_fn.fnmatch(f, pat) or _fn.fnmatch(os.path.basename(f), pat) for pat in ANALYSIS_PATTERNS)]
    for f in excluded:
        git("rm", "--cached", "-q", "--force", "--", f)
    # 6.7: scan the prepared diff for secrets, not only content-file
    diff = git("diff", "--cached").stdout
    if re.search(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16})", diff):
        print("ОТКАЗ: секрет в подготовленном диффе — пуш заблокирован, убери секрет из файлов")
        return 1
    if git("status", "--porcelain").stdout.strip():
        git("-c", "user.name=qwr-bot", "-c", "user.email=bot@qwr.local", "commit", "-m", getattr(a, "message", None) or "этап QWR: фиксация и публикация")
    git("fetch", remote, "main")
    r = git("rebase", f"{remote}/main")
    if r.returncode != 0:
        git("rebase", "--abort")
        print("ОТКАЗ: конфликт rebase, НЕ ПУБЛИКОВАТЬ, force запрещён"); return 1
    for _ in range(3):
        r = git("push", remote, "HEAD:main")
        if r.returncode == 0:
            print("MERGE OK main — СТОП: исследование в этом сообщении завершено, следующее только в новом сообщении или чате"); return 0
        git("fetch", remote, "main")
        if git("rebase", f"{remote}/main").returncode != 0:
            git("rebase", "--abort"); print("ОТКАЗ: конфликт rebase, НЕ ПУБЛИКОВАТЬ"); return 1
    print("ОТКАЗ: push main отклонён, НЕ ПУБЛИКОВАТЬ"); return 1

def cmd_publish(a):
    rc = _publish_gate(a)
    if rc: return rc
    if a.api == "github":
        tok = os.environ.get("QWR_TOKEN"); repo = a.repo or os.environ.get("QWR_REPO")
        if not tok or not repo: print("ОТКАЗ: нет QWR_TOKEN или репозитория"); return 1
        a.remote = "origin"
        return cmd_merge(a)
    print("LOCAL: пуш не выполнялся (api=local); этап зафиксирован — СТОП: исследование в этом сообщении завершено"); return 0

# ---------- reuse: prior / card-get ----------
def cmd_prior(a):
    rows = index_rows()
    dep = depend_rows()
    q = (a.query or "").lower()
    filters = any(getattr(a, k, None) for k in ("truth", "utility", "ground", "novelty"))
    matches = []
    for i, c in rows.items():
        truth = c[1]; util = c[8] if len(c) > 8 else ""
        ground = card_ground(i, dep)
        if truth == "ann" and not getattr(a, "show_ann", False): continue  # 2.4/22.4
        if getattr(a, "truth", None) and truth != a.truth: continue
        if getattr(a, "utility", None) and util != a.utility: continue
        if getattr(a, "ground", None) and ground != a.ground: continue
        if getattr(a, "novelty", None) and (c[2] if len(c) > 2 else "") != a.novelty: continue
        title = c[3] if len(c) > 3 else ""; method = c[4] if len(c) > 4 else ""
        if not q or q in title.lower() or q in method.lower() or q in i.lower():
            matches.append(c)
    if not q and not filters: matches = list(rows.values())[-10:]
    lines = []
    for c in matches[:20]:
        get = lambda k: c[k] if len(c) > k else ""
        title = get(3)[:60]  # 13.3: cut retelling only, bases stay full
        lines.append(f'{get(0)}\t{get(1)}\t{get(2)}\t{title}\tпольза:{get(8)}\tопора:{card_ground(get(0), dep)}\tоснования:{get(7) or "нет"}\t{get(5)}')
    text = "\n".join(lines) if lines else "нет прежних результатов по запросу"
    if est_text(text) > 800:
        text = "\n".join(lines[:8]) + "\n…сужай запрос (основания полные)"
    print(text); return 0

def cmd_cardget(a):
    p = os.path.join(FIX, "cards", a.id + ".md")
    if not os.path.isfile(p): print("нет карточки " + a.id); return 1
    txt = read(p)
    # 13.3: proof and recipe are NEVER cut; only retelling sections may be cut
    if est_text(txt) > 3000:
        parts = re.split(r"(?im)^##? (?:пересказ|обзор|summary)\s*$", txt)
        if len(parts) > 1:
            kept = parts[0]
            for i in range(1, len(parts), 2):
                body = parts[i + 1] if i + 1 < len(parts) else ""
                nxt = re.search(r"(?m)^##? ", body)
                kept += body[nxt.start():] if nxt else ""
            txt = kept + "\n…усечён только пересказ; доказательство и рецепт полные (триггер trunc_cardget)\n"
    print(txt); return 0

# ---------- check gate: precheck / lint ----------
def _run_predicate(p, predicate, header=True):
    lines = [l for l in read(p).splitlines() if l.strip()]
    if not lines: return None
    hdr = lines[0].split("\t")
    rows = lines[1:] if header else lines
    passed = failed = errors = 0; fails = []
    for ln in rows:
        cells = ln.split("\t")
        if header:
            row = {hdr[i]: cells[i] for i in range(min(len(hdr), len(cells)))}
        else:
            row = {f"c{i}": cells[i] for i in range(len(cells))}
        for k, v in list(row.items()):
            try: row[k] = int(v)
            except Exception:
                try: row[k] = float(v)
                except Exception: pass
        try:
            if _safe_eval(predicate, row): passed += 1
            else: failed += 1; fails.append(ln)
        except Exception as e:
            errors += 1; fails.append(ln + " (" + str(e) + ")")
    return passed, failed, errors, fails, len(rows)

def cmd_precheck(a):
    # 11.4: etalon FIRST; mismatch refuses publication regardless of own data
    if getattr(a, "etalon", None):
        ep = a.etalon if os.path.isabs(a.etalon) else os.path.join(ROOT, a.etalon)
        if not os.path.isfile(ep): print("нет эталона " + a.etalon); return 2
        r = _run_predicate(ep, a.predicate)
        if r is None: print("эталон пуст"); return 2
        passed, failed, errors, fails, tot = r
        if failed or errors:
            print(f"ЭТАЛОН РАСХОЖДЕНИЕ: нарушено {failed}, ошибок {errors} — отказ публикации независимо от своих данных")
            for f in fails[:5]: print("  " + f)
            return 1
        print(f"эталон: пройдено {passed}/{tot}")
    # 2.6: new conditional result against a proven card's saved data
    if getattr(a, "against", None):
        rows = index_rows(); c = rows.get(a.against)
        if not c: print("1 нет карточки " + a.against); return 1
        if c[1] not in ("prf", "def"): print("1 --against только prf|def"); return 1
        dp = os.path.join(ROOT, c[6]) if len(c) > 6 and c[6] else None
        if not dp or not os.path.isfile(dp): print("1 у доказанной карточки нет data"); return 1
        r = _run_predicate(dp, a.predicate)
        if r is None: print("data доказанной пуста"); return 2
        passed, failed, errors, fails, tot = r
        print(f"precheck --against {a.against}: пройдено {passed}, нарушено {failed}, ошибок {errors}, всего {tot}")
        if failed or errors:
            print(f"КОНФЛИКТ с доказанной {a.against}: редукция к противоречию")
            for f in fails[:5]: print("  " + f)
            if getattr(a, "id", None):
                n = next_data_num("PRECHECK")
                chain = (f"# PRECHECK-{n} — противоречие с доказанной {a.against}\n\n"
                         f"- новый результат: {a.id}\n- предикат: {a.predicate}\n- data доказанной: {c[6]}\n"
                         f"- нарушения:\n" + "\n".join("  " + f for f in fails[:10]) +
                         f"\n\nВывод: {a.id} получает ref (противоречие с {a.against}), далее каскад по 2.5.\n"
                         f"- версия: {composite_ver()}\n")
                write(os.path.join(FIX, "data", f"PRECHECK-{n}.md"), chain)
                if a.id in rows:
                    append(os.path.join(FIX, "INDEX.tsv"), _index_row_with_truth(rows[a.id], "ref", getattr(a, "by", "agent")) + "\n")
                cmd_cascade(argparse.Namespace(id=a.id, verdict="ref", by=getattr(a, "by", "agent"),
                                               reason=f"противоречие с {a.against}, PRECHECK-{n}",
                                               role=getattr(a, "role", None), owner=getattr(a, "owner", None),
                                               counter=os.path.join(FIX, "data", f"PRECHECK-{n}.md")))
            return 1
        return 0
    if not getattr(a, "data", None): print("нет data: укажи --data или --against/--etalon"); return 2
    p = a.data if os.path.isabs(a.data) else os.path.join(ROOT, a.data)
    if not os.path.isfile(p): print("нет data " + a.data); return 2
    r = _run_predicate(p, a.predicate, a.header)
    if r is None: print("data пуст"); return 2
    passed, failed, errors, fails, tot = r
    print(f"precheck: пройдено {passed}, нарушено {failed}, ошибок {errors}, всего {tot}")
    if fails:
        print("нарушения (первые 5):")
        for f in fails[:5]: print("  " + f)
    return 0 if failed == 0 and errors == 0 else 1

def cmd_lint(a):
    defects = []
    rows = index_rows()
    dep = depend_rows()
    ip = os.path.join(FIX, "INDEX.tsv")
    if os.path.isfile(ip):
        for line in read(ip).splitlines()[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            if len(c) != 12: defects.append(f"колонки {len(c)}!=12: {c[0] if c else '?'}")
    cards_dir = os.path.join(FIX, "cards"); bodies = {}; cardids = set()
    if os.path.isdir(cards_dir):
        for f in sorted(os.listdir(cards_dir)):
            if not f.endswith(".md"): continue
            cid = f[:-3]; cardids.add(cid)
            txt = read(os.path.join(cards_dir, f))
            h = hashlib.sha256(txt.encode()).hexdigest()
            if h in bodies: defects.append(f"дубль тела {cid}={bodies[h]}")
            bodies[h] = cid
            if re.search(r"%[a-z]\d+", txt): defects.append(f"плейсхолдер кода в {cid}")
            for field in ["истина:", "новизна:", "польза:", "опора:", "провенанс:"]:
                if not re.search(rf"^{field}", txt, re.M | re.I): defects.append(f"нет поля {field} в {cid}")
            if "допущения" not in txt.lower(): defects.append(f"нет раздела Допущения в {cid}")
            mv = re.search(r"версия:\s*(\S+)", txt)
            if mv and not mv.group(1).startswith("QWR:"): defects.append(f"штамп версии не QWR в {cid}")
            truth = card_field(txt, "истина"); nov = card_field(txt, "новизна")
            if truth and truth not in TRUTHS: defects.append(f"недопустимая истина {truth} в {cid}")
            if nov and nov not in NOVELTY: defects.append(f"недопустимая новизна {nov} в {cid}")
            ground = card_ground(cid, dep)
            gfield = card_field(txt, "опора")
            if gfield and gfield not in ("abs", "cnd"): defects.append(f"опора abs|cnd в {cid}")
            if gfield and gfield != ground: defects.append(f"опора карточки {gfield} != реестр {ground} в {cid}")
            if ground == "cnd" and truth == "prf": defects.append(f"prf при условной опоре в {cid}")
            if ground == "abs" and cid in dep:
                for b in dep[cid]["base"]:
                    bt = rows.get(b, ["", "opn"])[1]
                    if card_ground(b, dep) == "cnd" or bt not in ("prf", "def"):
                        defects.append(f"abs опирается на недоказанное {b} в {cid}")
            prov = card_field(txt, "провенанс")
            if prov and not ("@" in prov or "черновик агента" in prov or "наследие" in prov):
                defects.append(f"провенанс без источника repo/path@sha или вида автора в {cid}")
            # 11.1: seed cards and hypotheses carry five mandatory fields
            is_seed = truth == "hyp" or re.search(r"^посев:\s*да", txt, re.M | re.I)
            if is_seed:
                for field in ["параметр:", "эталон:", "тест:", "пол:", "приз:", "смена предмета:"]:
                    if not re.search(rf"^{field}", txt, re.M | re.I): defects.append(f"нет поля {field} в {cid}")
                et = card_field(txt, "эталон")
                if et:
                    if "источник:" not in et: defects.append(f"эталон без независимого источника в {cid}")
                    _rc = rows.get(cid, []); own_data = _rc[6] if len(_rc) > 6 else ""
                    if (own_data and own_data in et) or "свой прогон" in et:
                        defects.append(f"эталон равен собственному прогону в {cid}")
                prize = card_field(txt, "приз")
                if prize and "диапазон" in prize and not re.search(r"^новый вопрос:", txt, re.M | re.I):
                    defects.append(f"приз диапазон без нового вопроса в {cid}")
                sc = card_field(txt, "смена предмета")
                if sc == "да" and not re.search(r"^корень:", txt, re.M | re.I):
                    defects.append(f"смена предмета да без нового корня TERMS в {cid}")
            # 5.1-5.5: search recipes declare canonical form, measure, bound, completeness, degenerate guard
            method = card_field(txt, "метод")
            if re.search(r"(?i)(спуск|перебор|descent|enumerat)", method):
                for field in ["канон:", "мера:", "граница:", "полнота:", "вырожденные:"]:
                    if not re.search(rf"^{field}", txt, re.M | re.I):
                        defects.append(f"рецепт поиска без поля {field} в {cid}")
            if "ровно" in txt.lower() and truth == "emp" and not re.search(r"^полнота:", txt, re.M | re.I):
                defects.append(f"точная мощность без доказательства полноты в {cid}")
            if "сокращение" in txt.lower() and not re.search(r"^кратность:", txt, re.M | re.I):
                defects.append(f"сокращение поиска без оценки кратности в {cid}")
            # P1-16: LaTeX, заголовки глубже 3, индексные формулы, Самопроверка
            if re.search(r"\$[^$]+\$|\\\(|\\\[|\\frac|\\sum|\\int|\\begin\{", txt):
                defects.append(f"LaTeX в {cid}")
            if re.search(r"^#{4,}\s", txt, re.M):
                defects.append(f"заголовок глубже 3 в {cid}")
            if re.search(r"[_^]\{", txt):
                defects.append(f"индексная формула в {cid}")
            if truth in ("prf", "emp") and cid in rows and len(rows[cid]) > 6 and rows[cid][6]:
                dp = os.path.join(ROOT, rows[cid][6])
                if os.path.isfile(dp) and not re.search(r"самопроверка", txt, re.I):
                    defects.append(f"нет раздела Самопроверка в {cid}")
    for i, c in rows.items():
        card = c[5] if len(c) > 5 else ""
        if ";" in card: defects.append(f"склеенный путь карточки {i}")
        cp = os.path.join(ROOT, card) if card else None
        if not cp or not os.path.isfile(cp): defects.append(f"неполнота: карточка не существует {i}: {card}")
        data = c[6] if len(c) > 6 else ""
        if data and not os.path.isfile(os.path.join(ROOT, data)): defects.append(f"неполнота: data не существует {i}: {data}")
        truth = c[1] if len(c) > 1 else ""
        if truth in ("emp", "prf"):
            has_data = bool(data) and os.path.isfile(os.path.join(ROOT, data))
            has_proof = cp and os.path.isfile(cp) and re.search(r"доказательство", read(cp), re.I)  # 6.3 case-insensitive
            if not has_data and not has_proof: defects.append(f"неполнота: {truth} без data и доказательства {i}")
    for cid in cardids:
        if cid not in rows: defects.append(f"неполнота: карточка без строки INDEX {cid}")
    # 2.4: ann is never a lemma
    for i, d in dep.items():
        for b in d["base"]:
            if rows.get(b, ["", ""])[1] == "ann" and rows.get(i, ["", "opn"])[1] not in ("ann", "ref"):
                defects.append(f"опора на ann {b} в {i} — запусти каскад")
    # P1-16: протухший INDEX.md и циклы DEPEND
    imd = os.path.join(FIX, "INDEX.md")
    if os.path.isfile(imd) and os.path.isfile(ip) and os.path.getmtime(imd) < os.path.getmtime(ip):
        defects.append("INDEX.md протух (старее INDEX.tsv) — перегенерируй index md")
    cyc = _dep_cycles(dep)
    if cyc: defects.append("цикл DEPEND: " + ",".join(cyc))
    # block 0: Word/docx forbidden
    for base, _, fs in os.walk(FIX):
        for f in fs:
            if f.endswith((".doc", ".docx")): defects.append(f"Word/docx запрещён: {f}")
    drift, awaiting = _compute_drift_awaiting(rows)
    cache_write(drift, awaiting)  # 22.2: cache updated by lint
    if defects:
        print("LINT ДЕФЕКТЫ:")
        for d in defects: print("  " + d)
        return 1
    print("LINT OK"); return 0

def main():
    ap = argparse.ArgumentParser(prog="qwr.py", description="инструменты протокола QWR v1.0")
    ap.add_argument("--root", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("manifest"); m.add_argument("--check", action="store_true"); m.add_argument("--build")
    t = sub.add_parser("tokens"); t.add_argument("sub", choices=["est"]); t.add_argument("--files", nargs="+", required=True)
    d = sub.add_parser("dict"); d.add_argument("sub", choices=["load","lint","show"])
    d.add_argument("--codes"); d.add_argument("--file")
    c = sub.add_parser("card"); c.add_argument("--role", required=True)
    n = sub.add_parser("need"); n.add_argument("--role", required=True); n.add_argument("--lazy", action="store_true")
    slp = sub.add_parser("slice"); slp.add_argument("--api", choices=["local","github"], default=None)
    sub.add_parser("init")
    rs = sub.add_parser("resume"); rs.add_argument("--api", choices=["local","github"], default=None); rs.add_argument("--by")
    up = sub.add_parser("upgrade"); up.add_argument("--by")
    un = sub.add_parser("unpack"); un.add_argument("--file", required=True)
    sub.add_parser("migrate")
    dc = sub.add_parser("decompile"); dc.add_argument("--file", required=True)
    sub.add_parser("flow")
    dp = sub.add_parser("depend"); dp.add_argument("sub", choices=["add","list","get"])
    for x in ["--id","--base","--by","--role","--owner","--task"]: dp.add_argument(x)
    cs = sub.add_parser("cascade"); cs.add_argument("--id", required=True); cs.add_argument("--verdict", required=True, choices=["ref","prf"])
    cs.add_argument("--by", required=True); cs.add_argument("--reason"); cs.add_argument("--role"); cs.add_argument("--owner"); cs.add_argument("--counter")
    brp = sub.add_parser("branch"); brp.add_argument("sub", choices=["new","list","return","exhaust","get"])
    for x in ["--point","--card","--question","--parent","--angle","--reason","--status","--by","--role","--owner"]: brp.add_argument(x)
    bg = sub.add_parser("budget"); bg.add_argument("--task", required=True)
    ce = sub.add_parser("ceiling"); ce.add_argument("sub", choices=["show","set","auto","close","md"])
    for x in ["--key","--value","--scope","--reason","--expected","--by","--source","--task","--trigger","--branch",
              "--card","--spent","--shift","--mult","--role","--owner"]: ce.add_argument(x)
    for x in ["--range-classic","--new-question","--computed-cardinality","--completeness"]:
        ce.add_argument(x, action="store_true")
    ik = sub.add_parser("intake"); ik.add_argument("--source", required=True); ik.add_argument("--repo")
    ik.add_argument("--role"); ik.add_argument("--owner")
    ik.add_argument("--section"); ik.add_argument("--lines")
    co = sub.add_parser("cost"); co.add_argument("sub", nargs="?", choices=["record","stats"], default="record")
    for x in ["--task","--ops","--sec","--tokens","--tokens-est","--by","--branch","--role","--owner"]: co.add_argument(x)
    co.add_argument("--exact", action="store_true")
    cl = sub.add_parser("claim"); cl.add_argument("--role", required=True); cl.add_argument("--owner", required=True)
    cl.add_argument("--task"); cl.add_argument("--api", choices=["local","github"], default="local")
    rl = sub.add_parser("release"); rl.add_argument("--role", required=True); rl.add_argument("--owner", required=True)
    rl.add_argument("--task"); rl.add_argument("--stale", action="store_true")
    rl.add_argument("--api", choices=["local","github"], default="local")
    g = sub.add_parser("guard"); g.add_argument("--role", required=True); g.add_argument("--owner", required=True)
    g.add_argument("--paths", required=True); g.add_argument("--intent", choices=["create","write","append"], default="write")
    g.add_argument("--content-file"); g.add_argument("--task"); g.add_argument("--api", choices=["local","github"], default=None)
    tk = sub.add_parser("task"); tk.add_argument("sub", choices=["new","status","get","list"])
    for x in ["--id","--role","--owner","--block","--cost","--mem","--ceiling","--artifact","--accept","--question","--branch","--status","--note","--card"]:
        tk.add_argument(x)
    ix = sub.add_parser("index"); ix.add_argument("sub", choices=["append","md","check"]); ix.add_argument("--row")
    for x in ["--role","--owner","--by","--counter"]: ix.add_argument(x)
    j = sub.add_parser("journal"); j.add_argument("--text", required=True); j.add_argument("--by", required=True)
    j.add_argument("--role"); j.add_argument("--owner")
    b = sub.add_parser("birth"); b.add_argument("sub", nargs="?", choices=["record","list"], default="record")
    b.add_argument("--owner"); b.add_argument("--role"); b.add_argument("--task")
    ib = sub.add_parser("inbox"); ib.add_argument("sub", nargs="?", choices=["send","read"], default="send")
    ib.add_argument("--from", dest="frm"); ib.add_argument("--to")
    ib.add_argument("--kind"); ib.add_argument("--text")
    ib.add_argument("--role"); ib.add_argument("--owner")
    lg = sub.add_parser("ledger"); lg.add_argument("sub", nargs="?", choices=["show"], default="show")
    pk = sub.add_parser("park"); pk.add_argument("sub", choices=["check","set","unset"]); pk.add_argument("--branch"); pk.add_argument("--reason")
    rp = sub.add_parser("report"); rp.add_argument("--role", required=True); rp.add_argument("--owner", required=True)
    rp.add_argument("--task"); rp.add_argument("--result"); rp.add_argument("--numbers"); rp.add_argument("--shift")
    rp.add_argument("--read", nargs="*"); rp.add_argument("--exact"); rp.add_argument("--note")
    rp.add_argument("--state"); rp.add_argument("--verdict"); rp.add_argument("--reason"); rp.add_argument("--source")
    lv = sub.add_parser("lever"); lv.add_argument("--line", required=True)
    lv.add_argument("--source", choices=["owner","auto"], default="owner"); lv.add_argument("--by")
    lv.add_argument("--scope"); lv.add_argument("--api", choices=["local","github"], default="local")
    pb = sub.add_parser("publish"); pb.add_argument("--state", default="ЗЕЛЕНО"); pb.add_argument("--verdict", default="ПУБЛИКОВАТЬ")
    pb.add_argument("--api", choices=["local","github"], default="local"); pb.add_argument("--repo"); pb.add_argument("--message")
    mg = sub.add_parser("merge"); mg.add_argument("--remote", default="origin"); mg.add_argument("--api", choices=["local","github"], default="local"); mg.add_argument("--message")
    dr = sub.add_parser("doctor"); dr.add_argument("--measure", action="store_true"); dr.add_argument("--quiet", action="store_true")
    stq = sub.add_parser("selftest"); stq.add_argument("--quiet", action="store_true")
    pr = sub.add_parser("prior"); pr.add_argument("--query", default="")
    for x in ["--truth","--utility","--ground","--novelty"]: pr.add_argument(x)
    pr.add_argument("--show-ann", action="store_true")
    cg = sub.add_parser("card-get"); cg.add_argument("--id", required=True)
    pc = sub.add_parser("precheck"); pc.add_argument("--data", default=None); pc.add_argument("--predicate", required=True)
    pc.add_argument("--no-header", dest="header", action="store_false", default=True)
    pc.add_argument("--etalon"); pc.add_argument("--against"); pc.add_argument("--id"); pc.add_argument("--by")
    pc.add_argument("--role"); pc.add_argument("--owner")
    sub.add_parser("lint")
    vl = sub.add_parser("vol"); vl.add_argument("sub", choices=["pack","check","join","renumber","diff","log"])
    for x in ["--max-bytes","--target","--out","--file","--dir","--old","--new","--ns","--note"]: vl.add_argument(x)
    a = ap.parse_args()
    global ROOT, BOT, FIX
    if a.root:
        ROOT = find_root(a.root); BOT = os.path.join(ROOT,"qwr","bot")
        FIX = os.environ.get("QWR_FIXREALM") or os.path.join(ROOT,"fixrealm")
    fn = {"manifest":cmd_manifest,"tokens":cmd_tokens,"dict":cmd_dict,"card":cmd_card,"need":cmd_need,"init":cmd_init,
          "slice":cmd_slice,"claim":cmd_claim,"release":cmd_release,"guard":cmd_guard,"task":cmd_task,
          "index":cmd_index,"journal":cmd_journal,"birth":cmd_birth,"inbox":cmd_inbox,"park":cmd_park,
          "report":cmd_report,"lever":cmd_lever,"publish":cmd_publish,"merge":cmd_merge,"prior":cmd_prior,"card-get":cmd_cardget,"precheck":cmd_precheck,"lint":cmd_lint,"doctor":cmd_doctor,"selftest":cmd_selftest,
          "resume":cmd_resume,"upgrade":cmd_upgrade,"unpack":cmd_unpack,"vol":cmd_vol,"migrate":cmd_migrate,"decompile":cmd_decompile,"flow":cmd_flow,
          "depend":cmd_depend,"cascade":cmd_cascade,"branch":cmd_branch,"budget":cmd_budget,"ceiling":cmd_ceiling,"intake":cmd_intake,"cost":cmd_cost,"ledger":cmd_ledger}[a.cmd]
    sys.exit(fn(a))

if __name__ == "__main__":
    main()
```

## Футер

```json
{"part": 5, "of": 5, "composite": "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31", "files": [{"path": "qwr/bot/bin/qwr.py", "frag": [3, 3], "bytes": 293465, "sha256": "3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b"}], "prev": "QWR_v1.1_MONVOL4.md", "next": ""}
```
