# QWR v1.1 — МОНОЛИТ, ЧАСТЬ 4 ИЗ 5
НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ. Только анализ.
composite: QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31 | байт: 114118 | предел: 200000 | цель: 150000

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
| qwr/bot/bin/qwr.py | 293465 | 3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b | 2/3 |

## Тела файлов

### Файл `qwr/bot/bin/qwr.py` ЧАСТЬ 2/3
```python

def cmd_ledger(a):
    """P2-30: читатель реестра выданных PLN блоков номеров."""
    p = os.path.join(BOT, "a2a", "ledger.tsv")
    if not os.path.isfile(p): print("ledger пуст"); return 0
    print(read(p).rstrip("\n")); return 0

def _dep_cycles(dep):
    """P1-16: обнаружение циклов в DEPEND."""
    color = {i: 0 for i in dep}; cyc = []
    def dfs(u):
        color[u] = 1
        for b in dep.get(u, {}).get("base", []):
            if b not in dep: continue
            if color.get(b, 0) == 1: cyc.append(b)
            elif color.get(b, 0) == 0: dfs(b)
        color[u] = 2
    for i in dep:
        if color[i] == 0: dfs(i)
    return sorted(set(cyc))

# ---------- block 2: depend / cascade ----------
def _index_row_with_truth(c, truth, by):
    c = list(c) + [""] * (12 - len(c))
    c[1] = truth; c[9] = composite_ver(); c[10] = now(); c[11] = by
    return "\t".join(c[:12])

def cmd_depend(a):
    dep = depend_rows(); idx = index_rows()
    if a.sub == "add":
        rc = _guard_write(a, ["fixrealm/DEPEND.tsv"], "append")
        if rc: return rc
        cid = a.id
        bases = [b.strip() for b in (a.base or "").split(",") if b.strip()]
        if cid not in idx: print("1 нет карточки в INDEX " + cid); return 1
        for b in bases:
            if b not in idx: print("1 нет основания в INDEX " + b); return 1
        ground = "abs"
        for b in bases:
            if card_ground(b, dep) == "cnd" or idx[b][1] not in ("prf", "def"):
                ground = "cnd"
        if ground == "cnd":
            depth = 1 + max([cnd_depth(b, dep) for b in bases] or [0])
            if depth > CEILINGS["cnd_depth"]:
                print("1 глубина условной цепочки >3 — сначала гаси допущения"); return 1
            open_n = sum(1 for i, d in dep.items() if d["ground"] == "cnd"
                         and idx.get(i, ["", "opn"])[1] not in ("ref", "ann") and i != cid)
            if open_n + 1 > CEILINGS["assume_open"]:
                print("1 открытых допущений >5 — сначала гаси допущения"); return 1
            if len(idx) >= CEILINGS["cnd_share_min_cards"]:
                cnd_n = sum(1 for i in idx if card_ground(i, dep) == "cnd" and i != cid)
                if (cnd_n + 1) / len(idx) > CEILINGS["cnd_share"]:
                    print("1 доля cnd >30% — сначала гаси допущения"); return 1
        append(os.path.join(FIX, "DEPEND.tsv"), f"{cid}\t{','.join(bases)}\t{ground}\t{now()}\t{a.by}\n")
        print(f"200 опора {cid} = {ground} (основания: {','.join(bases) or 'нет'})")
        return 0
    if a.sub == "list":
        out = []
        for i, d in sorted(dep.items()):
            over = stages_since(d["at"]) > CEILINGS["assume_deadline"] and d["ground"] == "cnd"
            out.append(f"{i}\t{d['ground']}\tоснования:{','.join(d['base']) or 'нет'}\t{'OVERDUE' if over else ''}\t{d['at']}\t{d['by']}")
        print("\n".join(out) if out else "DEPEND пуст: все карточки abs")
        return 0
    if a.sub == "get":
        if a.id not in dep: print("1 нет опоры " + a.id); return 1
        print(json.dumps(dep[a.id], ensure_ascii=False)); return 0
    return 2

def cmd_cascade(a):
    """2.5: tool never edits card bodies; INDEX rows + conclusion + inbox + PLN revisions."""
    idx = index_rows(); dep = depend_rows()
    cid = a.id
    if cid not in idx: print("1 нет карточки " + cid); return 1
    rc = _guard_write(a, ["fixrealm/INDEX.tsv", "fixrealm/DEPEND.tsv"], "append")
    if rc: return rc
    rc = _guard_write(a, ["fixrealm/data/CASCADE-x.md"], "create")
    if rc: return rc
    dependents = set(); frontier = [cid]
    while frontier:
        cur = frontier.pop()
        for i, d in dep.items():
            if cur in d["base"] and i not in dependents and i != cid:
                dependents.add(i); frontier.append(i)
    ip = os.path.join(FIX, "INDEX.tsv")
    if a.verdict == "ref":
        ok, msg = _ref_grounds(cid, getattr(a, "counter", None))
        if not ok: print(msg); return 1
        if idx[cid][1] != "ref":
            append(ip, _index_row_with_truth(idx[cid], "ref", a.by) + "\n")
        ann = []
        for d in sorted(dependents):
            if d in idx and idx[d][1] != "ann":
                append(ip, _index_row_with_truth(idx[d], "ann", a.by) + "\n")
                ann.append(d)
        n = next_data_num("CASCADE")
        chain = "; ".join(f"{d} опирается на {','.join(dep[d]['base'])}" for d in sorted(dependents))
        write(os.path.join(FIX, "data", f"CASCADE-{n}.md"),
              f"# CASCADE-{n} — каскад аннулирования\n\n"
              f"- дата: {now()}\n- версия: {composite_ver()}\n- инициатор: {a.by}\n"
              f"- основание: карточка {cid} опровергнута (ref). Причина: {a.reason or 'контрпример или противоречие'}\n\n"
              f"## Затронутые карточки\n\n"
              f"Аннулированы (ann) транзитивно: {', '.join(ann) or 'нет'}.\n\n"
              f"Цепочка опор: {chain or 'нет зависимых'}.\n\n"
              f"ann — не ref: явного контрпримера к этим карточкам нет, опровергнуто их основание.\n"
              f"Тела карточек инструмент не правит: PLN выдаёт задачи-ревизии WRK, статус истины пересматривает владелец номера.\n")
        for d in ann:
            owner = idx[d][11] if len(idx[d]) > 11 else ""
            append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                {"from": "system", "to": owner or "PLN", "kind": "cascade_ann",
                 "text": f"карточка {d} аннулирована: основание {cid} опровергнуто, заключение CASCADE-{n}", "at": now()},
                ensure_ascii=False) + "\n")
        append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
            {"from": "system", "to": "PLN", "kind": "task_request",
             "text": f"ревизия тел карточек после CASCADE-{n}: {', '.join(ann) or 'нет'}", "at": now()}, ensure_ascii=False) + "\n")
        append(os.path.join(FIX, "JOURNAL.md"), f"- {now()} | cascade | {cid} ref -> ann у {', '.join(ann) or 'нет'}, CASCADE-{n}\n")
        _regen_index_md()
        print(f"200 каскад ref: ann у {', '.join(ann) or 'нет'}; заключение CASCADE-{n}")
        return 0
    if a.verdict == "prf":
        if idx[cid][1] != "prf": print("1 карточка не prf в INDEX"); return 1
        ok, msg = _prf_grounds(cid, a.by)
        if not ok: print(msg); return 1
        grounds = {i: d["ground"] for i, d in dep.items()}
        changed = True
        while changed:
            changed = False
            for i, d in dep.items():
                ng = "abs" if all(idx.get(b, ["", "opn"])[1] in ("prf", "def") and grounds.get(b, "abs") == "abs"
                                  for b in d["base"]) else "cnd"
                if ng != grounds[i]: grounds[i] = ng; changed = True
        promoted = []
        for i, g in sorted(grounds.items()):
            if g != dep[i]["ground"]:
                append(os.path.join(FIX, "DEPEND.tsv"), f"{i}\t{','.join(dep[i]['base'])}\t{g}\t{now()}\t{a.by}\n")
                if g == "abs": promoted.append(i)
        append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
            {"from": "system", "to": "PLN", "kind": "task_request",
             "text": f"каскад prf {cid}: ревизия поля опора и статуса истины у {', '.join(promoted) or 'нет'}; статус пересматривает владелец номера", "at": now()},
            ensure_ascii=False) + "\n")
        append(os.path.join(FIX, "JOURNAL.md"), f"- {now()} | cascade | {cid} prf -> abs у {', '.join(promoted) or 'нет'}\n")
        _regen_index_md()
        print(f"200 каскад prf: abs у {', '.join(promoted) or 'нет'}; статус истины пересматривает владелец номера")
        return 0
    print("1 вердикт ref|prf"); return 2

# ---------- block 4: branch ----------
def cmd_branch(a):
    br = branch_rows()
    bp = os.path.join(FIX, "BRANCH.tsv")
    def row(point, card, question, parent, depth, tried, status, angles):
        return f"{point}\t{card}\t{question}\t{parent}\t{depth}\t{tried}\t{status}\t{angles}\t{now()}\n"
    if a.sub == "new":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        depth = 1
        if a.parent:
            if a.parent not in br: print("1 нет родительской точки " + a.parent); return 1
            depth = br[a.parent]["depth"] + 1
        if depth > CEILINGS["branch_depth"]:
            print("1 глубина ветвления >4 — exhaust с запиской, не молчание"); return 1
        if a.point in br and br[a.point]["status"] == "park":
            print("1 точка заморожена, разморозка рычагом или новым углом"); return 1
        tried = br[a.point]["tried"] if a.point in br else 0
        old = br.get(a.point, {})
        status = getattr(a, "status", None) or "open"
        if status not in ("open", "done", "park", "ref", "ann", "returned"):
            print("1 статус open|done|park|ref|ann|returned"); return 1
        append(bp, row(a.point, a.card or old.get("card", ""), a.question or old.get("question", ""),
                       a.parent or old.get("parent", ""), depth, tried, status, ""))
        print(f"200 точка {a.point} глубина {depth} статус {status}")
        return 0
    if a.sub == "list":
        due = []
        for pnt, v in sorted(br.items()):
            kids = [w for w in br.values() if w["parent"] == pnt]
            closed = bool(kids) and all(w["status"] in ("done", "park", "ref", "ann") for w in kids)
            if v["status"] == "open" and closed: due.append(pnt)
            print(f"{pnt}\t{v['status']}\tглубина {v['depth']}\tвозвратов {v['tried']}\tдетей {len(kids)}\t{v['angles']}")
        print("return_due: " + (", ".join(due) if due else "нет"))
        return 0
    if a.sub == "return":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        if a.point not in br: print("1 нет точки " + a.point); return 1
        v = br[a.point]
        if v["status"] not in ("open", "returned"): print("1 возврат только из open/returned"); return 1
        kids = [w for w in br.values() if w["parent"] == a.point]
        if not kids or not all(w["status"] in ("done", "park", "ref", "ann") for w in kids):
            print("1 возврат только по факту закрытия всех детей"); return 1
        if v["tried"] >= CEILINGS["branch_returns"]:
            print("1 возвратов к точке >3 — exhaust park с запиской"); return 1
        if not a.angle:
            print("1 каждый возврат обязан назвать новый оператор или новый вопрос"); return 1
        append(bp, row(a.point, v["card"], v["question"], v["parent"], v["depth"], v["tried"] + 1, "returned", a.angle))
        append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
            {"from": "system", "to": "PLN", "kind": "task_request",
             "text": f"возврат к точке {a.point}: новый угол «{a.angle}», породить ветвления другим оператором (PLN или EUR)", "at": now()},
            ensure_ascii=False) + "\n")
        print(f"200 возврат {a.point} угол: {a.angle}")
        return 0
    if a.sub == "exhaust":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        if a.point not in br: print("1 нет точки " + a.point); return 1
        v = br[a.point]
        append(bp, row(a.point, v["card"], v["question"], v["parent"], v["depth"], v["tried"], "park", a.reason or "исчерпано"))
        print(f"200 park {a.point} с запиской: {a.reason or 'исчерпано'}")
        return 0
    if a.sub == "get":
        if a.point not in br: print("1 нет точки " + a.point); return 1
        print(json.dumps(br[a.point], ensure_ascii=False)); return 0
    return 2

# ---------- blocks 17.4 / 13: budget ----------
def cmd_budget(a):
    meta = task_meta(a.task)
    if not meta: print("1 нет задачи " + a.task); return 1
    files = task_closure(a.task)
    need = sum(e for _, e in files)
    b = subject_budget(meta.get("branch", a.task))
    print(json.dumps({"task": a.task, "need": need, "budget": b, "deficit": max(0, need - b),
                      "files": [{"path": p, "est": e} for p, e in files]}, ensure_ascii=False))
    return 0

# ---------- block 17: ceiling (auto-raise) ----------
def _ceil_files():
    dd = os.path.join(FIX, "data"); out = []
    if os.path.isdir(dd):
        for f in sorted(os.listdir(dd)):
            m = re.match(r"CEIL-(\d+)\.tsv$", f)
            if m: out.append((int(m.group(1)), os.path.join(dd, f)))
    return out

def _ceil_kv(p):
    kv = {}
    for line in read(p).splitlines()[1:]:
        c = line.split("\t")
        if len(c) >= 2: kv[c[0]] = c[1]
    return kv

def cmd_ceiling(a):
    cp = os.path.join(BOT, "a2a", "ceiling.tsv")
    if a.sub == "show":
        print(json.dumps({"hard_limits": LIMITS, "hard_ceilings": {k: v for k, v in CEILINGS.items()},
                          "soft": [dict(v) for v in ceiling_rows().values()]}, ensure_ascii=False))
        return 0
    if a.sub == "set":
        key = a.key
        if key in HARD_KEYS:
            print("1 жёсткий потолок не поднимается рычагом (только EDT правкой протокола)"); return 1
        if not getattr(a, "owner_lever", False):
            if getattr(a, "role", None) != "PLN": print("1 потолок рычагом ставит PLN"); return 1
            rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
            if rc: return rc
        if key == "ops":
            try: v = float(a.value)
            except Exception: print("1 значение ops число"); return 1
            if v > CEILINGS["ops_hard_max"]: print("1 выше жёсткого максимума операций"); return 1
        if key == "tokens" and a.value not in ("x1", "x2", "x4", "max"):
            print("1 ступени токены: x1|x2|x4|max"); return 1
        if key == "auto" and a.value not in ("on", "off"):
            print("1 авто: on|off"); return 1
        if getattr(a, "source", "owner") == "auto" and key in ("auto",):
            print("1 подделка рычага владельцем агентом запрещена"); return 1
        append(cp, f"{now()}\t{key}\t{a.value}\t{a.scope or 'global'}\t{a.reason or ''}\t{a.expected or ''}\t{a.by}\t{getattr(a, 'source', 'owner')}\n")
        append(os.path.join(FIX, "JOURNAL.md"), f"- {now()} | ceiling | {key}={a.value} область {a.scope or 'global'} причина: {a.reason or '—'}\n")
        _regen_ceiling_md()
        print(f"200 {key}={a.value} записан в ceiling.tsv")
        return 0
    if a.sub == "auto":
        if ceiling_get("auto") == "off":
            print("ОТКАЗ: АВТОПОТОЛОК ВЫКЛ — постоянный запрет владельца соблюдается"); return 1
        meta = task_meta(a.task) or {}
        branch = a.branch or meta.get("branch", a.task)
        trigger = a.trigger
        deficit = 0; files = []
        if trigger == "deficit":
            files = task_closure(a.task)
            need = sum(e for _, e in files)
            deficit = need - subject_budget(branch)
            if not files: print("ОТКАЗ: дефицит без списка файлов основанием не является"); return 1
            if deficit <= 0: print("ОТКАЗ: дефицита нет"); return 1
        elif trigger not in ("trunc_cardget", "narrow_prior", "narrow_slice", "precheck_big"):
            print("ОТКАЗ: неизвестный триггер"); return 1
        for n, p in _ceil_files():
            kv = _ceil_kv(p)
            if kv.get("задача") == a.task and "факт" not in kv:
                print("ОТКАЗ: второе поднятие в том же этапе запрещено — декомпозируй остаток"); return 1
        if no_shift_series(branch) >= CEILINGS["no_shift_ban"]:
            print("ОТКАЗ: серия этапов без сдвига — автоподнятие запрещено"); return 1
        if ceiling_get("ban", f"branch:{branch}") == "yes":
            print("ОТКАЗ: прошлое поднятие по ветке без сдвига — следующее запрещено"); return 1
        if a.card:
            c = index_rows().get(a.card)
            if c and c[2] == "unc":
                print("ОТКАЗ: неоплаченный долг новизны по этой карточке"); return 1
        if getattr(a, "range_classic", False) and not getattr(a, "new_question", False):
            print("ОТКАЗ: расширение диапазона классики без нового вопроса"); return 1
        cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=CEILINGS["auto_window_h"])).strftime("%Y-%m-%dT%H:%M:%SZ")
        cnt = sum(1 for n, p in _ceil_files() if _ceil_kv(p).get("ветка") == branch and _ceil_kv(p).get("at", "") > cutoff)
        if cnt >= CEILINGS["auto_per_branch"]:
            print("ОТКАЗ: лимит трёх автоподнятий по ветке за окно"); return 1
        key = a.key or "tokens"
        if key == "ops":
            if not (getattr(a, "computed_cardinality", False) and getattr(a, "completeness", False)):
                print("ОТКАЗ: ops только при точно вычисленной мощности с доказанной полнотой"); return 1
            cur = float(ceiling_get("ops", f"branch:{branch}") or CEILINGS["ops"])
            new = cur * 2
            if new > CEILINGS["ops"] * 2:
                print("ОТКАЗ: автоподнятие ops не более x2"); return 1
            cur_s, new_s = str(int(cur)), str(int(new))
        else:
            cur = ceiling_get("tokens", f"branch:{branch}") or "x1"
            steps = {"x1": "x2", "x2": "x4"}
            if cur not in steps: print("ОТКАЗ: выше x4 — только рычаг владельца ПОТОЛОК ТОКЕНЫ max"); return 1
            new = steps[cur]
            if int(CEILINGS["subject_default"] * float(new[1:])) > CEILINGS["window_tokens"] - CEILINGS["reserve_tokens"]:
                print("ОТКАЗ: жёсткий максимум — окно платформы минус резерв"); return 1
            cur_s, new_s = cur, new
        rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
        if rc: return rc
        rc = _guard_write(a, ["fixrealm/data/CEIL-x.tsv"], "create")
        if rc: return rc
        append(cp, f"{now()}\t{key}\t{new_s}\tbranch:{branch}\tтриггер {trigger}\t{a.expected or ''}\t{a.by}\tauto\n")
        n = next_data_num("CEIL")
        flist = "; ".join(f"{p}~{e}" for p, e in files) or "—"
        write(os.path.join(FIX, "data", f"CEIL-{n}.tsv"),
              "поле\tзначение\n"
              f"задача\t{a.task}\nбыло\t{cur_s}\nстало\t{new_s}\nдефицит\t{deficit}\n"
              f"файлы\t{flist}\nтриггер\t{trigger}\nожидаемый выигрыш\t{a.expected or '—'}\n"
              f"ветка\t{branch}\nat\t{now()}\nby\t{a.by}\nver\t{composite_ver()}\n")
        append(os.path.join(FIX, "JOURNAL.md"),
               f"- {now()} | autopotolok | {a.task} {key} {cur_s}->{new_s} триггер {trigger} дефицит {deficit} CEIL-{n}\n")
        tp = os.path.join(tasks_dir(), a.task + ".tsv")
        if os.path.isfile(tp):
            append(tp, f"{now()}\t{a.by}\t{task_status(a.task) or 'ready'}\tАВТОПОТОЛОК {key} {cur_s}->{new_s} триггер {trigger} CEIL-{n}\n")
        _regen_ceiling_md()
        print(f"АВТОПОТОЛОК: {key} {cur_s}->{new_s} ветка {branch} триггер {trigger} CEIL-{n}")
        return 0
    if a.sub == "close":
        rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
        if rc: return rc
        target = None
        for n, p in _ceil_files():
            kv = _ceil_kv(p)
            if kv.get("задача") == a.task and "факт" not in kv: target = (n, p)
        if not target: print("1 нет открытого поднятия по задаче"); return 1
        n, p = target
        append(p, f"факт\tрасход={a.spent}\tсдвиг={a.shift}\tкратность={a.mult or '—'}\tat={now()}\n")
        branch = _ceil_kv(p).get("ветка", a.task)
        if a.shift == "no":
            append(cp, f"{now()}\tban\tyes\tbranch:{branch}\tподнятие без сдвига\t—\t{a.by}\tauto\n")
        else:
            append(cp, f"{now()}\tban\tno\tbranch:{branch}\tсдвиг с кратностью {a.mult or '—'}\t—\t{a.by}\tauto\n")
        append(os.path.join(FIX, "JOURNAL.md"),
               f"- {now()} | autopotolok | факт {a.task} расход {a.spent} сдвиг {a.shift} кратность {a.mult or '—'}\n")
        _regen_ceiling_md()
        print(f"200 факт записан CEIL-{n}: расход {a.spent}, сдвиг {a.shift}")
        return 0
    if a.sub == "md":
        lines = ["# CEILING — человеческий вид потолков и автоподнятий", "",
                 "Генерируется из qwr/bot/a2a/ceiling.tsv и data/CEIL-*.tsv инструментом qwr.py ceiling md. Руками не править.", "",
                 "## Действующие мягкие потолки", "",
                 "| когда | ключ | значение | область | причина | ожидаемый выигрыш | кто | источник |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for v in ceiling_rows().values():
            lines.append(f"| {v['at']} | {v['key']} | {v['value']} | {v['scope']} | {v['reason'] or '—'} | {v['expected'] or '—'} | {v['by']} | {v['source']} |")
        lines += ["", "## Случаи автоподнятия: когда, кто, зачем, сколько, окупилось ли", ""]
        for n, p in _ceil_files():
            kv = _ceil_kv(p)
            lines.append(f"### CEIL-{n}")
            lines.append("")
            lines.append(f"- задача: {kv.get('задача','—')}; ветка: {kv.get('ветка','—')}")
            lines.append(f"- когда: {kv.get('at','—')}; кто: {kv.get('by','—')}; триггер: {kv.get('триггер','—')}")
            lines.append(f"- было {kv.get('было','—')} -> стало {kv.get('стало','—')}; дефицит: {kv.get('дефицит','—')}")
            lines.append(f"- зачем (ожидаемый выигрыш): {kv.get('ожидаемый выигрыш','—')}")
            lines.append(f"- файлы: {kv.get('файлы','—')}")
            fact = [l for l in read(p).splitlines() if l.startswith("факт\t")]
            lines.append(f"- окупилось: {fact[0] if fact else 'факт ещё не записан — этап не закрыт'}")
            lines.append("")
        write(os.path.join(FIX, "CEILING.md"), "\n".join(lines) + "\n")
        print(f"200 CEILING.md случаев={len(_ceil_files())}")
        return 0
    return 2

# ---------- block 15: intake ----------
INTAKE_COLS = ["source_repo","source_path","source_sha","lines","anchor","kind","raw","title","param","etalon","test_cost","floor","prize","dup_of","propose_truth","propose_novelty"]
ROUTES = {
    "def": ("def", "определение -> def"),
    "lemma": ("emp", "лемма с доказательством источника -> emp + ожидает CHK + задача CHK; prf при импорте запрещён"),
    "formula": ("hyp", "формула -> hyp + задача проверки"),
    "claim": ("hyp", "заявление без своего прогона -> hyp/opn + задача воспроизведения"),
    "counterexample": ("opn", "контрпример -> ref только после своей проверки; составной декомпозировать на арифметику и вычислительную часть"),
    "open": ("opn", "открытый вопрос -> opn"),
    "table": ("emp", "таблица -> эталон TSV в data + воспроизведение первым этапом"),
    "code": ("opn", "код -> артефакт с пометкой исполнялся: нет"),
    "link": ("opn", "ссылка -> кандидат LIT, не основание; LIT обязан открыть и датировать"),
    "limitation": ("opn", "ограничение -> opn + задача уточнения"),
}
SUB_DIGITS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUP_DIGITS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")

def _normalize_formula(s):
    """15.8: no LaTeX; Unicode indices; ambiguity -> blk, raw kept, nothing invented."""
    blk = False
    s = re.sub(r"_\{(\d+)\}", lambda m: m.group(1).translate(SUB_DIGITS), s)
    s = re.sub(r"\^\{(\d+)\}", lambda m: m.group(1).translate(SUP_DIGITS), s)
    s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    if re.search(r"\\[a-zA-Z]+|[_^]", s): blk = True
    return s, blk

def _detect_kind(text):
    t = text.lower()
    if re.search(r"^\s*" + FENCE, text, re.M): return "code"
    if re.search(r"\thttp|\[.*\]\(http|https?://", text) and len(text) < 400: return "link"
    if "определение" in t or "definition" in t: return "def"
    if "лемма" in t or "lemma" in t: return "lemma"
    if "контрпример" in t or "counterexample" in t: return "counterexample"
    if "открытый вопрос" in t or "open question" in t: return "open"
    if "ограничение" in t or "limitation" in t: return "limitation"
    if len([l for l in text.splitlines() if "\t" in l]) >= 2: return "table"
    if "формула" in t or "formula" in t or re.search(r"[_^=]", text): return "formula"
    return "claim"

def cmd_intake(a):
    p = a.source if os.path.isabs(a.source) else os.path.join(ROOT, a.source)
    if not os.path.isfile(p): print("1 нет источника " + a.source); return 1
    raw = read(p)  # 15.5: source is read-only; intake never edits or deletes it
    sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    rel_src = os.path.relpath(p, ROOT).replace(os.sep, "/") if p.startswith(ROOT) else a.source
    sp = os.path.join(BOT, "a2a", "sources.tsv")
    known = []
    if os.path.isfile(sp):
        known = [l.split("\t") for l in read(sp).splitlines()[1:] if l.strip()]
    dd = os.path.join(FIX, "data")
    for f in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        if f.startswith("INTAKE-") and f.endswith(".tsv"):
            body = read(os.path.join(dd, f))
            if sha in body:
                print(f"INTAKE IDEMPOTENT draft=fixrealm/data/{f} sha={sha[:12]} (повторный импорт того же sha)")
                return 0
    if not any(k[0] == rel_src and k[1] == sha for k in known):
        append(sp, f"{rel_src}\t{sha}\t{now()}\n")
    lines = raw.splitlines()
    if a.lines:
        lo, hi = a.lines.split("-"); lines = lines[int(lo) - 1:int(hi)]
    sections = []; cur = []
    for l in lines:
        if re.match(r"^#{1,3} ", l) and cur:
            sections.append(cur); cur = [l]
        else: cur.append(l)
    if cur: sections.append(cur)
    if a.section:
        idxs = [int(x) - 1 for x in a.section.split(",")]
        sections = [sections[i] for i in idxs if 0 <= i < len(sections)]
    n = next_data_num("INTAKE")
    rc = _guard_write(a, [f"fixrealm/data/INTAKE-{n}.tsv"], "create")
    if rc: return rc
    draft = os.path.join(dd, f"INTAKE-{n}.tsv")
    idx = index_rows()
    titles = {i: re.sub(r"\W+", "", c[3].lower()) for i, c in idx.items() if len(c) > 3}
    rows = []
    for k, sec in enumerate(sections, 1):
        text = "\n".join(sec).strip()
        if not text: continue
        kind = _detect_kind(text)
        title = sec[0].lstrip("# ").strip()[:120] if sec else text[:120]
        norm, blk = _normalize_formula(text)
        if blk: norm = "blk: неоднозначная формула, сырое сохранено; " + norm
        etalon = ""
        if kind == "table":
            trows = [l for l in sec if "\t" in l]
            ep = os.path.join(dd, f"INTAKE-{n}-table-{k}.tsv")
            write(ep, "\n".join(trows) + "\n")
            etalon = os.path.relpath(ep, ROOT).replace(os.sep, "/")
        if kind == "code":
            cp2 = os.path.join(dd, f"INTAKE-{n}-code-{k}.txt")
            write(cp2, "# исполнялся: нет\n" + text + "\n")
        dup = ""
        tn = re.sub(r"\W+", "", title.lower())
        for i, t in titles.items():
            if tn and (tn == t or (len(tn) > 10 and (tn in t or t in tn))): dup = i; break
        pt, route = ROUTES[kind]
        cells = [a.repo or "", rel_src, sha, f"1-{len(lines)}", f"sec{k}", kind,
                 norm.replace("\t", " ").replace("\n", "\\n"), title, "", etalon, "", "", "",
                 dup, pt, "unc"]
        rows.append("\t".join(cells))
    write(draft, "\t".join(INTAKE_COLS) + "\n" + "\n".join(rows) + "\n")
    append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
        {"from": "system", "to": "PLN", "kind": "task_request",
         "text": f"черновик INTAKE-{n}: {len(rows)} кандидатов; маршруты по kind, статусы источника не наследуются; новизна unc, долг LIT", "at": now()},
        ensure_ascii=False) + "\n")
    print(f"INTAKE OK draft=fixrealm/data/INTAKE-{n}.tsv rows={len(rows)} sha={sha[:12]} источник только чтение")
    return 0

# ---------- block 23: cost facts ----------
def cmd_cost(a):
    if a.sub == "stats":
        ratios = []
        for n, p in _cost_files():
            kv = _ceil_kv(p)
            if a.branch and kv.get("ветка") != a.branch: continue
            try:
                e, f = float(kv.get("ops_est", 0)), float(kv.get("ops_fact", 0))
                if e > 0: ratios.append(f / e)
            except Exception: pass
        avg = round(sum(ratios) / len(ratios), 2) if ratios else None
        defect = avg is not None and (avg > 2 or avg < 0.5)
        print(json.dumps({"branch": a.branch or "все", "n": len(ratios), "avg_ratio": avg,
                          "defect": defect}, ensure_ascii=False))
        return 0
    meta = task_meta(a.task) or {}
    ops_est = float(meta.get("cost_ops", 0) or 0)
    ops_fact = float(a.ops or 0)
    div = round(ops_fact / ops_est, 2) if ops_est else None
    n = next_data_num("COST")
    rc = _guard_write(a, [f"fixrealm/data/COST-{n}.tsv"], "create")
    if rc: return rc
    branch = meta.get("branch", a.task)
    write(os.path.join(FIX, "data", f"COST-{n}.tsv"),
          "поле\tзначение\n"
          f"задача\t{a.task}\nops_est\t{ops_est}\nops_fact\t{ops_fact}\nsec\t{a.sec or '—'}\n"
          f"tokens_est\t{a.tokens_est or '—'}\ntokens_fact\t{a.tokens or '—'}\n"
          f"divergence\t{div if div is not None else '—'}\nветка\t{branch}\n"
          f"exact\t{'да' if a.exact else 'нет (оценка)'}\nat\t{now()}\nby\t{a.by}\nver\t{composite_ver()}\n")
    tp = os.path.join(tasks_dir(), a.task + ".tsv")
    if os.path.isfile(tp):
        append(tp, f"{now()}\t{a.by}\t{task_status(a.task) or 'ready'}\tфакт расхода ops={ops_fact} сек={a.sec or '—'} токены={a.tokens or '—'} расхождение={div} COST-{n}\n")
    print(f"200 COST-{n} записан: ops {ops_est} -> {ops_fact}, расхождение {div}")
    return 0

def _cost_files():
    dd = os.path.join(FIX, "data"); out = []
    if os.path.isdir(dd):
        for f in sorted(os.listdir(dd)):
            m = re.match(r"COST-(\d+)\.tsv$", f)
            if m: out.append((int(m.group(1)), os.path.join(dd, f)))
    return out

# ---------- block 25: vol — части монолита для внешнего анализа (офлайн, без git) ----------
# MONVOL-части — артефакты анализа: pack -> одна часть проверяющей нейросети -> join обратно.
# Части никогда не уезжают в живой репозиторий: .gitignore *MONVOL*.md, upgrade карантинит (22.5).
import ast
VOL_LIMIT = 200000
VOL_TARGET = 150000
VOL_PASS_MIN, VOL_PASS_MAX = 8000, 12000
VOL_NAME_RE = re.compile(r"^QWR_v1\.1_MONVOL(\d+)(?:-(\d+))?\.md$")
VOL_HEAD_RE = re.compile(
    r"\A# QWR v1\.1 — МОНОЛИТ, ЧАСТЬ (\d+) ИЗ (\d+)\n"
    r"НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ\. Только анализ\.\n"
    r"composite: (\S+) \| байт: (\d+) \| предел: (\d+) \| цель: (\d+)\n")
VOL_MARK_RE = re.compile(r"^### Файл `([^`]+)`(?: ЧАСТЬ (\d+)/(\d+))?[ \t]*$", re.M)
VOL_SECRET_RE = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")
VOL_PASS_KEYS = ["### Цель протокола", "### Карта частей", "### LIMITS и CEILINGS",
                 "### Инварианты G10", "### Оси, роли, развилка", "### Контракт инструмента",
                 "### Матрица прав ролей", "### Глоссарий DSL↔русский (30)",
                 "### Правила возврата результата", "### Реестр дефектов"]
VOL_RETURN_RULES = (
    "1. Правь только файлы этой части. Пути не менять, файлы не удалять, не переименовывать.\n"
    "2. Отдавай ТОЛЬКО изменённые файлы целиком, в тех же маркерах и оградах. Никаких «остальное без изменений», никаких многоточий, никаких диффов.\n"
    "3. Файл, не влезающий в один ответ, отдавай фрагментами «ЧАСТЬ k/n» по границам def/class. Один ответ — не больше примерно 60000 байт кода.\n"
    "4. Если часть после правок превысила 200000 Б — разрежь её на MONVOLk-1.md, MONVOLk-2.md и обнови паспорт и футер. Сквозную перенумерацию сделает инструмент при сборке.\n"
    "5. Не поднимать жёсткие лимиты, не вшивать предметную математику в протокол, не перенумеровывать карточки, не удалять следы и рождения.\n"
    "6. В конце — список правок: что, зачем, какой инвариант закрыт.")
VOL_HUMAN = ["README.md", "qwr/GUIDE.md", "qwr/HANDBOOK.md", "SELFTEST.md", ".gitignore"]
VOL_CONTRACT = [
    "manifest — sha256 состава: CORRUPT/UPDATE/OK",
    "tokens — оценка байт→токенов, не счётчик",
    "dict — %s из TERMS, lint кодов; card/need — карточка, needs+lazy",
    "init — каркас; slice — срез (кэш дрейфа)",
    "resume — init+manifest+doctor+развилка; первая команда агента",
    "upgrade — манифест, карантин MONOLITH/MONVOL, .gitignore",
    "unpack — монолит без фрагментов по маркерам «Файл `путь`»",
    "vol pack/check/join/renumber/diff/log — части; log — реестр частей, ТДВ (блок 25)",
    "migrate — наследие; decompile — русский DSL; flow — граф (7 проверок)",
    "depend — add/list/get; cascade — ref/prf по DEPEND (гейты осей)",
    "branch — new/list/get/return/exhaust (return из open/returned); budget — против потолка (<=18000)",
    "ceiling — мягкие потолки; intake — черновик источника, только чтение",
    "cost — record/stats; claim/release — захват/освобождение (лимит, след, аренда)",
    "guard — права по путям/intent (роль+владелец, задача из замка, github)",
    "task — new/status/get/list; ledger show; index/journal/birth/inbox — append+read/list (12 колонок)",
    "park — заморозка; report — <=30 строк (СОСТОЯНИЕ/ВЕРДИКТ, причина<=10, exact+source)",
    "lever — приказы; publish/merge — гейт отчёта+фиксации+lint; токен в env, git rm --cached",
    "prior/card-get — прошлые карточки; precheck — на данных (AST-белый список)",
    "lint — «неполнота» (LaTeX/циклы/Самопроверка/INDEX.md); doctor/selftest --quiet; INDEX.md/CEILING.md регенерируются",
    "selftest — A–G+V+P+Q+R (165), --quiet, без сети; git<2.28 SKIP; %s",
]
VOL_GLOSSARY = [
    ("GOSUB / SUB", "вызов подпрограммы / подпрограмма"),
    ("RETURN", "возврат; значение развилки"),
    ("IF / THEN / ELSE", "условие / тогда / иначе"),
    ("GOTO / LABEL", "переход / метка"),
    ("NEXT", "следующий кандидат развилки"),
    ("DIM", "объявление факта/бюджета"),
    ("DENY", "запрет действия"),
    ("ASSERT", "ограничение (счётчик цикла)"),
    ("GATE", "шлюз входа, файл старта"),
    ("CARD", "карточка роли: права, needs"),
    ("needs / lazy", "обязательные модули / по факту"),
    ("slice", "срез состояния"),
    ("claim / release", "захват / освобождение роли"),
    ("guard", "проверка прав до записи"),
    ("intent", "create / write / append"),
    ("write / create_only / deny", "запись / только создание / запрет"),
    ("lever (РЫЧАГ)", "приказ владельца, не задача"),
    ("publish / merge", "публикация / слияние в main"),
    ("precheck", "проверка на своих данных"),
    ("lint", "линт карточек и реестров"),
    ("doctor", "аудит поставки"),
    ("selftest", "золотые случаи на синтетике"),
    ("flow", "линт графа DSL"),
    ("fork / FORK_ORDER", "развилка / канон порядка"),
    ("cascade / depend", "каскад вердикта по основаниям"),
    ("branch / park", "ветка / заморозка без сдвига"),
    ("ceiling", "мягкий потолок, автоподнятие"),
    ("intake", "импорт источника черновиком"),
    ("cost", "факт расхода против оценки"),
    ("trace (след)", "append-only журнал задачи"),
]
VOL_DEFECTS = [
    "P0-1…P0-11 — qwr.py: ЗАКРЫТЫ этапом 2 (b28), блок 26; негативные 18/18.",
    "P1-12…P1-27 — qwr.py: ЗАКРЫТЫ этапом 3 (b29), блок 27; негативные 16/16.",
    "P2-28…P2-36 — ЗАКРЫТЫ этапом 4 (b30): читатели/регенерация/«неполнота»/quiet/переиспользование/HANDBOOK; группа R, 4/4.",
    "P2-31 — закрыт блоком 25 (vol); недетерминизм 15.11 исправлен.",
    "Принадлежность дефекта части — по карте частей.",
]

def _vol_permatrix():
    D0 = ["qwr/bot/GATE.txt", "qwr/bot/roles/*", "qwr/bot/mod/*", "qwr/bot/dict/*",
          "qwr/bot/bin/*", "MANIFEST.json", "README.md", "SELFTEST.md", "qwr/GUIDE.md", "qwr/HANDBOOK.md"]
    W0 = ["fixrealm/INDEX.tsv", "fixrealm/JOURNAL.md", "qwr/bot/a2a/inbox.jsonl"]
    C0 = ["qwr/bot/a2a/births/*", "qwr/bot/a2a/locks/*"]
    def short(p):
        p = p.strip()
        for a, b in (("qwr/bot/a2a/", "a2a/"), ("fixrealm/", "fr/"), ("qwr/bot/", "bot/")):
            if p.startswith(a): return b + p[len(a):]
        return p
    def fmt(lst, base, tag):
        if any(b not in lst for b in base): return ",".join(short(p) for p in lst)
        extras = [short(p) for p in lst if p not in base]
        return tag + ("+" + ",".join(extras) if extras else "")
    rows = ["Легенда: a2a/=qwr/bot/a2a/, fr/=fixrealm/, bot/=qwr/bot/; W0=fr/INDEX.tsv,fr/JOURNAL.md,a2a/inbox.jsonl; "
            "C0=a2a/births/*,a2a/locks/*; D0=bot/*,MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md,qwr/HANDBOOK.md.",
            "| роль | write | create_only | deny |", "|---|---|---|---|"]
    for r in ["PLN", "WRK", "EUR", "CHK", "LIT", "IDE", "SYN", "AUD", "EDT"]:
        c = card_text(r) or ""
        wl = [p.strip() for p in parse_card_field(c, "write").split(",") if p.strip()]
        cl = [p.strip() for p in parse_card_field(c, "create_only").split(",") if p.strip()]
        dn = [p.strip() for p in parse_card_field(c, "deny").split(",") if p.strip()]
        rest = [short(p) for p in dn if p not in D0]
        has_d0 = all(p in dn for p in D0)
        d = ("D0+" + ",".join(rest)) if has_d0 and rest else ("D0" if has_d0 else ",".join(rest))
        rows.append(f"| {r} | {fmt(wl, W0, 'W0')} | {fmt(cl, C0, 'C0')} | {d} |")
    return "\n".join(rows)

def _vol_passport(partmap, ver, limit, target):
    L = ["### Цель протокола",
         "Открытие или положительный сдвиг, зафиксированный так, что человек найдёт и переиспользует его через месяц, всё забыв.",
         "", "### Карта частей"]
    L += partmap
    L += ["Часть самодостаточна: у проверяющей нейросети может не быть доступа к репозиторию и другим частям.",
          f"Сборка {ver}; предел {limit} Б, цель {target} Б; рез по границам файлов/def/class/баннеров.",
          "", "### LIMITS и CEILINGS",
          "Жёсткие лимиты накладных (никогда не поднимаются; правка только EDT):",
          "| ключ | предел |", "|---|---|"]
    for k, v in LIMITS.items(): L.append(f"| {k} | {v} |")
    L += ["Потолки безопасности и экономические дефолты (мягкий бюджет — a2a/ceiling.tsv):",
          "| ключи | значения |", "|---|---|"]
    for ks in [("ops","ops_hard_max"), ("sec","mem_mb","out_mb"), ("cheap","khi_max","lease_min"),
               ("agents_max","cnd_depth","assume_open"), ("cnd_share","cnd_share_min_cards"),
               ("branch_depth","branch_returns","assume_deadline"), ("lit_threshold","syn_cards","subject_default"),
               ("window_tokens","reserve_tokens"), ("auto_window_h","auto_per_branch"),
               ("stages_no_shift_park","no_shift_ban")]:
        L.append("| " + ", ".join(ks) + " | " + ", ".join(f"{CEILINGS[k]:g}" for k in ks) + " |")
    L += ["", "### Инварианты G10 (никогда, не отменяются рычагом)",
          "- токен в файлах/истории; force-push в main; пуш красного; правка протокола не-EDT",
          "- удаление карточек/следов/рождений; перенумерация",
          "- повышение статуса без основания; «не найдено» как открытие",
          "- задача без оценки стоимости; чужие роли/словари целиком",
          "- выдуманная работа; вопросы владельцу посреди цикла",
          "- оценка как точный расход; «эврика» как статус истины",
          "", "### Оси, роли, развилка",
          "Истина: def определение, prf доказано, emp эмпирически, hyp гипотеза, opn мнение, ref опровергнуто, ann аннулировано.",
          "Новизна: cls классика, knw известно, nfd не найдено в литературе (>=2 источника с датой, иначе unc), unc не проверялось.",
          "emp→prf: письменное доказательство + CHK другим агентом; prf→ref: только явный контрпример.",
          "Роли: PLN план; WRK исполнение; EUR гипотезы; CHK проверка; LIT литература; IDE посев; SYN обзор; AUD аудит дрейфа; EDT правка протокола.",
          "FORK_ORDER (канон, источник — код): CHK→LIT→PLN→AUD→EUR→WRK→SYN→IDE; EDT вне развилки, по рычагу.",
          "", "### Контракт инструмента (что реально проверяет сегодня)"]
    L += ["- " + s for s in VOL_CONTRACT]
    L += ["", "### Матрица прав ролей (из карточек)", _vol_permatrix(),
          "", "### Глоссарий DSL↔русский (30)", "| термин | русский |", "|---|---|"]
    for t, r in VOL_GLOSSARY: L.append(f"| {t} | {r} |")
    L += ["", "### Правила возврата результата (дословно)", VOL_RETURN_RULES,
          "", "### Реестр дефектов (раздел C; статус на момент сборки)"]
    L += ["- " + s for s in VOL_DEFECTS]
    return "\n".join(L) + "\n"

def _vol_task(kind, ids):
    if kind == "human":
        t = ("Сверяй документы с фактическим поведением инструмента (контракт в паспорте). Таблица приёмки не должна "
             "завышать: PASS только если проверка реально существует и проходит. Ссылок на несуществующие файлы быть "
             "не должно. Числа бюджетов и лимитов не менять, смысл протокола и инварианты G10 не менять. "
             "Пройдено: документы не противоречат коду, секретов нет, ограды и маркеры целы.")
    elif kind == "dsl":
        t = ("Проверяй граф: каждый GOSUB имеет SUB и RETURN; метки достижимы; FORK_ORDER канонический и единственный; "
             "needs роли == GOSUB минус lazy; жёсткие лимиты не дублируются числами; изоляция ролей (роль ссылается "
             "только на себя). Пройдено: flow OK. Менять нельзя: FORK_ORDER, числа лимитов, права ролей без решения "
             "владельца. Прямых дефектов списка C в DSL нет: DSL — контракт, который инструмент обязан исполнять.")
    else:
        t = ("Каждый python-фрагмент обязан проходить ast.parse отдельно. Правь дефекты этой части по реестру ID, "
             "на каждый — регрессионный тест, который падает на старом коде. Не поднимать жёсткие LIMITS/CEILINGS, "
             "не вшивать предметную математику, не резать внутри def/class/строки, FENCE строить в рантайме. "
             "Пройдено: ast.parse фрагмента, selftest зелёный, дефект закрыт тестом. Сборка сверит sha256 целого "
             "файла при join; изменённый байт без правки футера — отказ.")
    if ids: t += "\nДефекты этой части: " + ids + "."
    return t

def _vol_cut_lines(text, rel):
    lines = text.splitlines(keepends=True)
    if rel.endswith(".py"):
        tree = ast.parse(text)
        cuts, prev_end = [], 0
        for node in tree.body:
            start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
            j = start - 1
            while j > prev_end and (lines[j - 1].strip() == "" or lines[j - 1].lstrip().startswith("#")):
                j -= 1
            cuts.append(j + 1)
            prev_end = node.end_lineno
    else:
        cuts = [1] + [i + 1 for i, l in enumerate(lines) if i > 0 and (l.strip() == "" or l.startswith("# ----------"))]
    cuts = sorted(set(cuts))
    if not cuts or cuts[0] != 1: cuts = [1] + cuts
    return cuts, lines

def _vol_fragments(text, rel, n, max_bytes=None):
    """n фрагментов примерно поровну по границам верхнего уровня; склейка '\\n'.join(bodies)+'\\n' == text.
    max_bytes — жёсткий предел байт на фрагмент; None returned, если не осуществить."""
    cuts, lines = _vol_cut_lines(text, rel)
    if n > len(cuts): return None
    offs = [0]
    for l in lines: offs.append(offs[-1] + len(l.encode("utf-8")))
    total = offs[-1]
    if max_bytes is not None and total > n * max_bytes: return None
    chosen = [1]
    for i in range(1, n):
        ideal = total * i / n
        cands = [c for c in cuts if c > chosen[-1] and len([x for x in cuts if x > c]) >= n - 1 - i]
        if max_bytes is not None:
            base = offs[chosen[-1] - 1]
            cands = [c for c in cands if offs[c - 1] - base <= max_bytes
                     and total - offs[c - 1] <= (n - i) * max_bytes]
        if not cands: return None
        best = min(cands, key=lambda c: (abs(offs[c - 1] - ideal), lines[c - 2].strip() == "" if c >= 2 else False))
        chosen.append(best)
    chosen.append(len(lines) + 1)
    bodies = []
    for i in range(n):
        chunk = "".join(lines[chosen[i] - 1:chosen[i + 1] - 1])
        if not chunk.endswith("\n"): return None
        bodies.append(chunk[:-1])
    if "\n".join(bodies) + "\n" != text: return None
    if rel.endswith(".py"):
        for b in bodies:
            try: ast.parse(b)
            except SyntaxError: return None
    return bodies

def _vol_entry(rel, fk, fn, body, full_bytes, full_sha):
    return {"rel": rel, "fk": fk, "fn": fn, "body": body, "bytes": full_bytes, "sha": full_sha}

def _vol_render(k, N, entries, passport, task, ver, limit, target):
    rest = ("\n## Паспорт части (одинаковый во всех частях, 8–12 кБ)\n\n" + passport +
            "\n## Задание проверяющей нейросети\n\n" + task +
            "\n\n## Состав части\n\n| файл | байт | sha256 | фрагмент |\n|---|---|---|---|\n")
    for e in entries:
        rest += f"| {e['rel']} | {e['bytes']} | {e['sha']} | {e['fk']}/{e['fn']} |\n"
    rest += "\n## Тела файлов\n\n"
    for e in entries:
        marker = "### Файл `" + e["rel"] + "`" + (f" ЧАСТЬ {e['fk']}/{e['fn']}" if e["fn"] > 1 else "")
        lang = "python" if e["rel"].endswith(".py") else "text"
        rest += marker + "\n" + FENCE + lang + "\n" + e["body"] + "\n" + FENCE + "\n\n"
    footer = {"part": k, "of": N, "composite": ver,
              "files": [{"path": e["rel"], "frag": [e["fk"], e["fn"]], "bytes": e["bytes"], "sha256": e["sha"]} for e in entries],
              "prev": f"QWR_v1.1_MONVOL{k - 1}.md" if k > 1 else "",
              "next": f"QWR_v1.1_MONVOL{k + 1}.md" if k < N else ""}
    rest += "## Футер\n\n" + FENCE + "json\n" + json.dumps(footer, ensure_ascii=False) + "\n" + FENCE + "\n"
    n = 0
    for _ in range(8):
        head = (f"# QWR v1.1 — МОНОЛИТ, ЧАСТЬ {k} ИЗ {N}\n"
                "НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ. Только анализ.\n"
                f"composite: {ver} | байт: {n} | предел: {limit} | цель: {target}\n")
        txt = head + rest
        n2 = len(txt.encode("utf-8"))
        if n2 == n: return txt
        n = n2
    return txt

def _vol_sections(txt):
    # «## » внутри огороженных тел — не секции: учитываем состояние ограды.
    heads, in_fence, pos = [], False, 0
    for line in txt.splitlines(keepends=True):
        st = line.rstrip("\n")
        if st.startswith(FENCE): in_fence = not in_fence
        elif not in_fence and st.startswith("## "): heads.append((pos, st[3:].strip()))
        pos += len(line)
    secs = {}
    for i, (pos, name) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(txt)
        secs[name] = txt[pos:end]
    return secs, [h[1] for h in heads]

def _vol_verify(txt, numbering=True):
    errs = []
    m = VOL_HEAD_RE.match(txt)
    if not m: return None, ["нет шапки части (3 строки: заголовок, НЕ ДЛЯ ЗАГРУЗКИ, composite)"]
    k, N, ver, nbytes, limit, target = int(m[1]), int(m[2]), m[3], int(m[4]), int(m[5]), int(m[6])
    actual = len(txt.encode("utf-8"))
    if limit > VOL_LIMIT: errs.append(f"предел {limit} выше жёстких 200000")
    if actual > limit: errs.append(f"размер части {actual} Б выше предела {limit} Б")
    if numbering and nbytes != actual: errs.append(f"байт в шапке {nbytes} != фактических {actual}")
    secs, order = _vol_sections(txt)
    need = ["Паспорт части (одинаковый во всех частях, 8–12 кБ)", "Задание проверяющей нейросети",
            "Состав части", "Тела файлов", "Футер"]
    if order != need: errs.append("секции не в порядке: " + " / ".join(order))
    pas = secs.get(need[0], "")
    pb = len(pas.encode("utf-8"))
    if not (VOL_PASS_MIN <= pb <= VOL_PASS_MAX): errs.append(f"паспорт {pb} Б вне 8000–12000")
    for key in VOL_PASS_KEYS:
        if key not in pas: errs.append("в паспорте нет раздела " + key)
    if VOL_RETURN_RULES not in pas: errs.append("правила возврата не дословно")
    gm = re.search(r"### Глоссарий DSL↔русский \(30\)\n(.*?)(?=\n### |\Z)", pas, re.S)
    if gm:
        grows = [l for l in gm.group(1).splitlines() if l.startswith("| ")][1:]
        if len(grows) != 30: errs.append(f"глоссарий {len(grows)} терминов вместо 30")
    if not secs.get(need[1], "").strip(): errs.append("пустое задание")
    bodies_sec = secs.get(need[3], "")
    entries = []
    marks = list(VOL_MARK_RE.finditer(bodies_sec))
    if not marks: errs.append("нет маркеров тел файлов")
    for i, mm in enumerate(marks):
        rel, fk, fn = mm.group(1), int(mm.group(2) or 1), int(mm.group(3) or 1)
        tail = bodies_sec[mm.end():]
        fm = re.match(r"\n" + FENCE + r"(python|text)\n(.*?)\n" + FENCE, tail, re.S)
        if not fm:
            errs.append(f"{rel}: нет ограды тела после маркера"); continue
        lang, body = fm.group(1), fm.group(2)
        want = "python" if rel.endswith(".py") else "text"
        if lang != want: errs.append(f"{rel}: ограда {lang} вместо {want}")
        if not body: errs.append(f"{rel}: пустое тело")
        if any(l.startswith("### Файл `") for l in body.splitlines()):
            errs.append(f"{rel}: строка-маркер внутри тела")
        if any(l.strip() == FENCE for l in body.splitlines()):
            errs.append(f"{rel}: тройные кавычки внутри тела")
        if VOL_SECRET_RE.search(body): errs.append(f"{rel}: секрет в теле")
        if fn == 1 and body.endswith("\n"): errs.append(f"{rel}: тело кончается \\n (хвост файла должен быть ровно один \\n)")
        if fn > 1 and fk == fn and body.endswith("\n"): errs.append(f"{rel}: последний фрагмент кончается \\n")
        if rel.endswith(".py"):
            try: ast.parse(body)
            except SyntaxError as ex: errs.append(f"{rel} фрагмент {fk}/{fn}: ast.parse {ex}")
        entries.append({"rel": rel, "fk": fk, "fn": fn, "body": body})
    foot_sec = secs.get(need[4], "")
    fjm = re.search(FENCE + r"json\n(.*?)\n" + FENCE, foot_sec, re.S)
    footer = None
    if not fjm: errs.append("нет json-футера")
    else:
        try: footer = json.loads(fjm.group(1))
        except Exception as ex: errs.append(f"футер не json: {ex}")
    if footer:
        if numbering:
            if footer.get("part") != k: errs.append("footer part != шапка")
            if footer.get("of") != N: errs.append("footer of != шапка")
            prev = f"QWR_v1.1_MONVOL{k - 1}.md" if k > 1 else ""
            nxt = f"QWR_v1.1_MONVOL{k + 1}.md" if k < N else ""
            if footer.get("prev") != prev or footer.get("next") != nxt: errs.append("footer prev/next неверны")
        if footer.get("composite") != ver: errs.append("footer composite != шапка")
        ff = footer.get("files", [])
        if len(ff) != len(entries): errs.append("футер: число файлов != числу тел")
        for e, fe in zip(entries, ff):
            if fe.get("path") != e["rel"] or fe.get("frag") != [e["fk"], e["fn"]]:
                errs.append(f"футер не совпадает с маркером {e['rel']} {e['fk']}/{e['fn']}")
                continue
            if e["fn"] == 1:
                data = (e["body"] + "\n").encode("utf-8")
                if len(data) != fe.get("bytes"): errs.append(f"{e['rel']}: байт {len(data)} != футер {fe.get('bytes')}")
                if hashlib.sha256(data).hexdigest() != fe.get("sha256"): errs.append(f"{e['rel']}: sha256 тела != футер")
            e["bytes"], e["sha"] = fe.get("bytes"), fe.get("sha256")
    comp = secs.get(need[2], "")
    crows = [l for l in comp.splitlines() if l.startswith("| ")][1:]
    if len(crows) != len(entries): errs.append("таблица состава: число строк != числу тел")
    for e, row in zip(entries, crows):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] != e["rel"] or cells[3] != f"{e['fk']}/{e['fn']}":
            errs.append(f"таблица состава не совпадает с {e['rel']}")
        elif e["fn"] == 1 and (cells[1] != str(e.get("bytes")) or cells[2] != e.get("sha")):
            errs.append(f"таблица состава: байт/sha не совпали с футером {e['rel']}")
    seen = {}
    for e in entries:
        seen.setdefault(e["rel"], []).append(e["fk"])
    for rel, ks in seen.items():
        if ks != list(range(ks[0], ks[0] + len(ks))): errs.append(f"{rel}: фрагменты не непрерывны в части")
    info = {"k": k, "N": N, "ver": ver, "limit": limit, "target": target,
            "entries": entries, "passport": pas, "footer": footer}
    return info, errs

def _vol_group_of(rel):
    if rel in VOL_HUMAN: return "human"
    if rel.endswith(".py"): return "py"
    return "dsl"

def _vol_pack(a):
    limit = int(getattr(a, "max_bytes", None) or VOL_LIMIT)
    target = int(getattr(a, "target", None) or VOL_TARGET)
    if limit > VOL_LIMIT: print("PACK ОТКАЗ: предел выше жёстких 200000"); return 1
    if target > limit: target = limit
    out = getattr(a, "out", None) or os.path.join(ROOT, "parts")
    if not os.path.isabs(out): out = os.path.join(ROOT, out)
    texts = {}
    for rel in EXPECTED_FILES:
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p): print("PACK ОТКАЗ: нет файла " + rel); return 1
        t = read(p)
        if not t: print("PACK ОТКАЗ: пустой файл " + rel); return 1
        if not t.endswith("\n") or t.endswith("\n\n"):
            print("PACK ОТКАЗ: " + rel + " не заканчивается ровно одним \\n"); return 1
        if any(l.strip() == FENCE for l in t.splitlines()):
            print("PACK ОТКАЗ: " + rel + " содержит строку с тройными кавычками"); return 1
        if any(l.startswith("### Файл `") for l in t.splitlines()):
            print("PACK ОТКАЗ: " + rel + " содержит строку-маркер тела"); return 1
        if VOL_SECRET_RE.search(t): print("PACK ОТКАЗ: секрет в " + rel); return 1
        texts[rel] = t
    dsl = [r for r in EXPECTED_FILES if _vol_group_of(r) == "dsl"]
    py = [r for r in EXPECTED_FILES if _vol_group_of(r) == "py"]
    groups = [VOL_HUMAN, dsl, py]
    ver = composite_ver()
    overhead = 13000
    plan = None
    for _attempt in range(8):
        plan, sizes = [], []
        for group in groups:
            cur, cur_bytes = [], 0
            for rel in group:
                t = texts[rel]
                b = len(t.encode("utf-8"))
                sha = hashlib.sha256(t.encode("utf-8")).hexdigest()
                if b + overhead > target:
                    if cur: plan.append(cur); cur, cur_bytes = [], 0
                    budget = target - overhead
                    if rel.endswith(".py"):
                        tl = t.splitlines(keepends=True)
                        biggest = 0
                        for node in ast.parse(t).body:
                            st = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
                            biggest = max(biggest, len("".join(tl[st - 1:node.end_lineno]).encode("utf-8")))
                        if biggest > budget:
                            print(f"PACK ОТКАЗ: {rel}: узел верхнего уровня {biggest} Б больше бюджета фрагмента {budget} Б (рез внутри def запрещён); поднимите --target")
                            return 1
                    nfr = max(2, math.ceil(b / max(1, budget)))
                    frags = None
                    while nfr <= 400:
                        frags = _vol_fragments(t, rel, nfr, target - overhead)
                        if frags and all(len(f.encode("utf-8")) + overhead <= limit for f in frags): break
                        frags = None; nfr += 1
                    if not frags: print(f"PACK ОТКАЗ: {rel} не режется по границам верхнего уровня"); return 1
                    for i, fb in enumerate(frags, 1):
                        plan.append([_vol_entry(rel, i, len(frags), fb, b, sha)])
                else:
                    if cur and cur_bytes + b + overhead > target:
                        plan.append(cur); cur, cur_bytes = [], 0
                    cur.append(_vol_entry(rel, 1, 1, t[:-1], b, sha)); cur_bytes += b
            if cur: plan.append(cur)
        N = len(plan)
        partmap = []
        for i, entries in enumerate(plan, 1):
            kind = _vol_group_of(entries[0]["rel"])
            layer = {"human": "человеческий слой", "dsl": "машинный DSL", "py": "qwr.py"}[kind]
            if kind == "dsl":
                names = "GATE.txt, dict/subject.kv, 9 карточек ролей, 17 модулей"
            elif kind == "py":
                names = ", ".join(f"фрагмент {e['fk']}/{e['fn']}" for e in entries)
            else:
                names = ", ".join(e["rel"] for e in entries)
            partmap.append(f"- MONVOL{i} — {layer}: {names}")
        passport = _vol_passport(partmap, ver, limit, target)
        pb = len(passport.encode("utf-8"))
        if not (VOL_PASS_MIN <= pb <= VOL_PASS_MAX):
            print(f"PACK ОТКАЗ: паспорт {pb} Б вне 8000–12000 — правь тексты паспорта"); return 1
        rendered, worst_over = [], 0
        for i, entries in enumerate(plan, 1):
            kind = _vol_group_of(entries[0]["rel"])
            ids = {"human": "P2-28, P2-29, P2-33, P2-35 (доки)", "dsl": "нет прямых (контракт для кода)",
                   "py": "P0-1…P0-11, P1-12…P1-27, P2-30/32/34/36"}[kind]
            task = _vol_task(kind, ids)
            txt = _vol_render(i, N, entries, passport, task, ver, limit, target)
            rendered.append(txt)
            sz = len(txt.encode("utf-8"))
            body_bytes = sum(len(e["body"].encode("utf-8")) for e in entries)
            worst_over = max(worst_over, sz - body_bytes)
            sizes.append(sz)
        if all(s <= target for s in sizes): break
        overhead = worst_over + 300
    else:
        print("PACK ОТКАЗ: не удалось уложить части в цель"); return 1
    if any(s > limit for s in sizes): print("PACK ОТКАЗ: часть выше предела"); return 1
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if VOL_NAME_RE.match(f): os.remove(os.path.join(out, f))
    print(f"PACK OK parts={N} composite={ver} предел={limit} цель={target}")
    for i, txt in enumerate(rendered, 1):
        name = f"QWR_v1.1_MONVOL{i}.md"
        data = txt.encode("utf-8")
        write(os.path.join(out, name), txt)
        print(f"  {name}\t{len(data)} Б\tsha256={hashlib.sha256(data).hexdigest()}")
    return 0

def _vol_collect(d):
    if not os.path.isdir(d): return None, ["нет каталога " + d]
    names = [f for f in os.listdir(d) if VOL_NAME_RE.match(f)]
    if not names: return None, ["нет частей MONVOL в " + d]
    if any(VOL_NAME_RE.match(f).group(2) for f in names):
        return None, ["есть имена с суффиксом дробления — сначала vol renumber"]
    names.sort(key=lambda f: int(VOL_NAME_RE.match(f).group(1)))
    parts, errs = [], []
    for f in names:
        info, ee = _vol_verify(read(os.path.join(d, f)))
        if ee: errs += [f + ": " + e for e in ee]
        if info: parts.append(info)
    if errs: return None, errs
    N = parts[0]["N"]
    ks = [p["k"] for p in parts]
    if ks != list(range(1, N + 1)):
        missing = [i for i in range(1, N + 1) if i not in ks]
        errs += [f"часть {i} из {N} отсутствует (QWR_v1.1_MONVOL{i}.md)" for i in missing]
    if len(set(p["ver"] for p in parts)) != 1: errs.append("composite разных частей не совпадает")
    if len(set(p["passport"] for p in parts)) != 1: errs.append("паспорт не одинаков во всех частях")
    files = {}
    for p in parts:
        for e in p["entries"]:
            fi = files.setdefault(e["rel"], {"n": e["fn"], "bytes": e["bytes"], "sha": e["sha"], "frags": {}})
            if fi["n"] != e["fn"] or fi["bytes"] != e["bytes"] or fi["sha"] != e["sha"]:
                errs.append(f"{e['rel']}: футеры частей расходятся (frag/bytes/sha)")
            if e["fk"] in fi["frags"]: errs.append(f"{e['rel']}: фрагмент {e['fk']} продублирован")
            fi["frags"][e["fk"]] = e["body"]
    out = {}
    for rel, fi in files.items():
        miss = [i for i in range(1, fi["n"] + 1) if i not in fi["frags"]]
        if miss:
            errs += [f"{rel}: фрагмент {i}/{fi['n']} отсутствует" for i in miss]
            continue
        content = "\n".join(fi["frags"][i] for i in range(1, fi["n"] + 1)) + "\n"
        data = content.encode("utf-8")
        if len(data) != fi["bytes"]: errs.append(f"{rel}: байт {len(data)} != футер {fi['bytes']}")
        if hashlib.sha256(data).hexdigest() != fi["sha"]: errs.append(f"{rel}: sha256 не совпал с футером")
        out[rel] = content
    if errs: return None, errs
    missing = [r for r in EXPECTED_FILES if r not in out]
    extra = [r for r in out if r not in EXPECTED_FILES]
    if missing: return None, ["в составе нет файла " + r for r in missing]
    if extra: return None, ["лишний файл вне состава " + r for r in extra]
    return out, []

def _vol_join(a):
    d = a.dir if os.path.isabs(a.dir) else os.path.join(ROOT, a.dir)
    files, errs = _vol_collect(d)
    if errs:
        print("JOIN ОТКАЗ:")
        for e in errs: print("  " + e)
        return 1
    out = getattr(a, "out", None) or os.path.join(ROOT, "QWR_v1.1_joined")
    if not os.path.isabs(out): out = os.path.join(ROOT, out)
    if os.path.abspath(out) == ROOT: print("JOIN ОТКАЗ: --out не может быть корнем поставки"); return 1
    for rel, content in files.items(): write(os.path.join(out, rel), content)
    print(f"JOIN OK files={len(files)} out={out}")
    return 0

def _vol_renumber(a):
    d = a.dir if os.path.isabs(a.dir) else os.path.join(ROOT, a.dir)
    if not os.path.isdir(d): print("RENUMBER ОТКАЗ: нет каталога " + d); return 1
    names = [f for f in os.listdir(d) if VOL_NAME_RE.match(f)]
    if not names: print("RENUMBER ОТКАЗ: нет частей MONVOL"); return 1
    names.sort(key=lambda f: (int(VOL_NAME_RE.match(f).group(1)), int(VOL_NAME_RE.match(f).group(2) or 0)))
    items, errs = [], []
    for f in names:
        txt = read(os.path.join(d, f))
        info, ee = _vol_verify(txt, numbering=False)
        if ee: errs += [f + ": " + e for e in ee]
        else: items.append((f, txt, info))
    if errs:
        print("RENUMBER ОТКАЗ:")
        for e in errs: print("  " + e)
        return 1
    N = len(items)
    tmpnames = []
    for i, (old, txt, info) in enumerate(items, 1):
        txt2 = re.sub(r"\A# QWR v1\.1 — МОНОЛИТ, ЧАСТЬ \d+ ИЗ \d+",
                      f"# QWR v1.1 — МОНОЛИТ, ЧАСТЬ {i} ИЗ {N}", txt)
        fm = re.search(FENCE + r"json\n(.*?)\n" + FENCE, txt2, re.S)
        foot = json.loads(fm.group(1))
        foot["part"], foot["of"] = i, N
        foot["prev"] = f"QWR_v1.1_MONVOL{i - 1}.md" if i > 1 else ""
        foot["next"] = f"QWR_v1.1_MONVOL{i + 1}.md" if i < N else ""
        txt2 = txt2[:fm.start(1)] + json.dumps(foot, ensure_ascii=False) + txt2[fm.end(1):]
        for _ in range(8):
            n = len(txt2.encode("utf-8"))
            txt3 = re.sub(r"(composite: \S+ \| байт: )\d+", lambda mm: mm.group(1) + str(n), txt2, count=1)
            if len(txt3.encode("utf-8")) == n: txt2 = txt3; break
            txt2 = txt3
        tn = f".__renum_tmp_{i}"
        write(os.path.join(d, tn), txt2); tmpnames.append((old, tn, f"QWR_v1.1_MONVOL{i}.md"))
    for old, tn, new in tmpnames:
        op = os.path.join(d, old)
        if os.path.isfile(op): os.remove(op)
    for old, tn, new in tmpnames:
        os.rename(os.path.join(d, tn), os.path.join(d, new))
        print(f"  {old} -> {new}")
    print(f"RENUMBER OK parts={N}")
    return 0

def _vol_diff(a):
    def load(d):
        if not os.path.isabs(d): d = os.path.join(ROOT, d)
        if os.path.isdir(d) and any(VOL_NAME_RE.match(f) for f in os.listdir(d)):
            return _vol_collect(d)
        files = {}
        for rel in EXPECTED_FILES:
            p = os.path.join(d, rel)
            if os.path.isfile(p): files[rel] = read(p)
        if not files: return None, ["нет поставки в " + d]
        return files, []
    old, e1 = load(a.old)
    new, e2 = load(a.new)
    if e1 or e2:
        print("DIFF ОТКАЗ:")
        for e in e1 + e2: print("  " + e)
        return 1
    changed = [r for r in old if r in new and old[r] != new[r]]
    added = [r for r in new if r not in old]
    removed = [r for r in old if r not in new]
    for r in sorted(changed):
        print(f"ИЗМЕНЁН {r} ({len(old[r].encode('utf-8'))} -> {len(new[r].encode('utf-8'))} Б)")
    for r in sorted(added): print("ДОБАВЛЕН " + r)
    for r in sorted(removed): print("УДАЛЁН " + r)
    print(f"DIFF OK изменено={len(changed)} добавлено={len(added)} удалено={len(removed)}")
    return 0

def cmd_vol(a):
    need_arg = {"check": "file", "join": "dir", "renumber": "dir", "log": "file"}.get(a.sub)
    if need_arg and not getattr(a, need_arg, None):
        print(f"VOL ОТКАЗ: для {a.sub} нужен --{need_arg}"); return 2
    if a.sub == "diff" and (not getattr(a, "old", None) or not getattr(a, "new", None)):
        print("VOL ОТКАЗ: для diff нужны --old и --new"); return 2
    if a.sub == "pack": return _vol_pack(a)
    if a.sub == "check":
        p = a.file if os.path.isabs(a.file) else os.path.join(ROOT, a.file)
        if not os.path.isfile(p): print("VOL CHECK ОТКАЗ: нет файла " + a.file); return 1
        txt = read(p)
        info, errs = _vol_verify(txt)
        if errs:
            print("VOL CHECK ОТКАЗ " + os.path.basename(p) + ":")
            for e in errs: print("  " + e)
            return 1
        print(f"VOL CHECK OK {os.path.basename(p)} часть {info['k']}/{info['N']} байт {len(txt.encode('utf-8'))}")
        return 0
    if a.sub == "join": return _vol_join(a)
    if a.sub == "renumber": return _vol_renumber(a)
    if a.sub == "diff": return _vol_diff(a)
    if a.sub == "log":
        p = a.file if os.path.isabs(a.file) else os.path.join(ROOT, a.file)
        if not os.path.isfile(p): print("VOL LOG ОТКАЗ: нет файла " + a.file); return 1
        raw = open(p, "rb").read(); txt = raw.decode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        info, errs = _vol_verify(txt)
        m = VOL_NAME_RE.match(os.path.basename(p))
        num = info.get("k") if info else (int(m.group(1)) if m else 0)
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        ns = getattr(a, "ns", None) or "НС (не указана)"
        rp = os.path.join(BOT, "a2a", "vol_registry.json")
        reg = {}
        if os.path.isfile(rp):
            try: reg = json.loads(read(rp))
            except Exception: reg = {}
        key = str(num); e = reg.get(key)
        if not e:
            e = {"part": num, "created_at": mt, "first_sha": sha, "last_modified_at": mt, "check_count": 0, "checks": []}
            reg[key] = e
        if e.get("last_sha") != sha: e["last_modified_at"] = mt
        e["last_sha"] = sha; e["last_checked_at"] = now(); e["last_ns"] = ns
        e["check_count"] = int(e.get("check_count", 0)) + 1
        e["checks"].append({"at": now(), "ns": ns, "sha": sha, "result": "FAIL" if errs else "OK"})
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        write(rp, json.dumps(reg, ensure_ascii=False, indent=1) + "\n")
        res = "ОТКАЗ" if errs else "OK"
        print(f"ТДВ — реестр частей монолита. Вставь/замени запись части {num} (проверка {res}):")
        print("")
        print(f"| {num} | {e['created_at']} | {e['last_checked_at']} | {e['check_count']} | {e['last_modified_at']} | {ns} | {sha} |")
        print("")
        print(f"<!-- часть {num} из {info.get('N') if info else '?'}, sha256={sha}, проверка={res} -->")
        if errs:
            for x in errs[:3]: print("<!-- дефект: " + x + " -->")
        return 1 if errs else 0
    return 2

# ---------- init (21.2: idempotent tool operation, never overwrites) ----------
FIX_HEADER = "id\ttruth\tnovelty\ttitle\tmethod\tcard\tdata\tlinks\tutility\tver\tat\tby\n"
DEPEND_HEADER = "id\tbase\tground\tat\tby\n"
BRANCH_HEADER = "point\tcard\tquestion\tparent\tdepth\tbranches_tried\tstatus\tnext_angles\tat\n"
CEILING_HEADER = "at\tkey\tvalue\tscope\treason\texpected\tby\tsource\n"
SOURCES_HEADER = "path\tsha\tat\n"
LEDGER_HEADER = "task\trole\towner\tblock\tcost_ops\tmem_mb\tartifact\tstatus\tver\tat\n"
TERMS_SEED = ("# TERMS — определения предмета\n\n"
              "Протокол предметно-нейтрален: предметные термины определяет PLN здесь, не в протоколе.\n\n"
              "<!--DICT:BEGIN-->\n# предметный словарь: код пробел ключ; новые термины добавляет PLN\n<!--DICT:END-->\n")

def cmd_init(a=None):
    created = existing = 0
    def ensure(rel, content=None, is_dir=False):
        nonlocal created, existing
        p = os.path.join(ROOT, rel)
        if is_dir:
            if os.path.isdir(p): existing += 1
            else: os.makedirs(p, exist_ok=True); created += 1
            return
        if os.path.isfile(p): existing += 1; return
        os.makedirs(os.path.dirname(p), exist_ok=True)
        write(p, content if content is not None else "")
        created += 1
    ensure("fixrealm", is_dir=True); ensure("fixrealm/cards", is_dir=True); ensure("fixrealm/data", is_dir=True)
    ensure("fixrealm/cards/.gitkeep"); ensure("fixrealm/data/.gitkeep")
    ensure("fixrealm/INDEX.tsv", FIX_HEADER)
    ensure("fixrealm/TERMS.md", TERMS_SEED)
    ensure("fixrealm/JOURNAL.md", "# JOURNAL — датированный журнал этапов\n")
    ensure("fixrealm/DEPEND.tsv", DEPEND_HEADER)
    ensure("fixrealm/BRANCH.tsv", BRANCH_HEADER)
    ensure("qwr/bot/a2a/tasks", is_dir=True); ensure("qwr/bot/a2a/births", is_dir=True); ensure("qwr/bot/a2a/locks", is_dir=True)
    ensure("qwr/bot/a2a/tasks/.gitkeep"); ensure("qwr/bot/a2a/births/.gitkeep"); ensure("qwr/bot/a2a/locks/.gitkeep")
    ensure("qwr/bot/a2a/ledger.tsv", LEDGER_HEADER)
    ensure("qwr/bot/a2a/inbox.jsonl", "")
    ensure("qwr/bot/a2a/park.tsv", "branch\tstatus\treason\tat\n")
    ensure("qwr/bot/a2a/ceiling.tsv", CEILING_HEADER)
    ensure("qwr/bot/a2a/sources.tsv", SOURCES_HEADER)
    if not getattr(a, "quiet", False):
        print(f"INIT OK created={created} existing={existing} (идемпотентно, ничего не перезаписано)")
    return 0

# ---------- doctor ----------
def cmd_doctor(a):
    checks = []
    def ck(name, ok, detail=""): checks.append((name, ok, detail))
    cmd_init(argparse.Namespace(quiet=True))  # 6.6: absence of fixrealm is not FAIL after init
    for p in ["qwr/bot/GATE.txt","MANIFEST.json","qwr/bot/dict/subject.kv","qwr/bot/roles/PLN.txt",
              "qwr/bot/mod/needs.txt","fixrealm/INDEX.tsv","fixrealm/DEPEND.tsv","fixrealm/BRANCH.tsv",
              "qwr/bot/a2a/ceiling.tsv"]:
        ck("структура "+p, os.path.isfile(os.path.join(ROOT,p)))
    ck("шлюз<=3000", est_file(os.path.join(BOT,"GATE.txt")) <= 3000)
    # 22.1: needs limit = MAX over roles of the sum of THEIR needs, not the mod/ catalog sum.
    # Lazy modules (assume, branch, seed, boot, intake, lever, econ) never break the delivery.
    role_needs = {}
    for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]:
        c = card_text(r)
        if not c: continue
        ns = [n.strip() for n in parse_card_field(c, "needs").split(",") if n.strip()]
        role_needs[r] = sum(est_file(os.path.join(BOT,"mod",n+".txt")) for n in ns
                            if os.path.isfile(os.path.join(BOT,"mod",n+".txt")))
    maxneeds = max(role_needs.values()) if role_needs else 0
    ck("needs max по ролям<=6000", maxneeds <= 6000,
       "; ".join(f"{r}={v}" for r, v in sorted(role_needs.items())))
    gate = est_file(os.path.join(BOT,"GATE.txt"))
    for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]:
        c = card_text(r)
        ck(f"карточка {r}<=800", c is not None and est_text(c) <= 800)
        ck(f"роль {r}<=2500", est_file(os.path.join(BOT,"roles",r+".txt")) <= 2500)
        refs = re.findall(r"roles/([A-Z]+)\.txt", read(os.path.join(BOT,"roles",r+".txt")))
        ck(f"изоляция {r}", all(x == r for x in refs))
        if c:
            needs = parse_card_field(c,"needs").split(",")
            nt = sum(est_file(os.path.join(BOT,"mod",n.strip()+".txt")) for n in needs if n.strip() and os.path.isfile(os.path.join(BOT,"mod",n.strip()+".txt")))
            inp = gate + est_text(c) + est_file(os.path.join(BOT,"roles",r+".txt")) + nt + 1500 + 500
            ck(f"вход {r}<=18000", inp <= 18000, str(inp))
    import contextlib, io as _io
    missing = [rel for rel in EXPECTED_FILES if not os.path.isfile(os.path.join(ROOT, rel))]
    ck("состав поставки полон", not missing, ",".join(missing))
    orphans = []
    for base, dirs, fs in os.walk(BOT):
        dirs[:] = [d for d in dirs if d not in ("a2a", "__pycache__")]
        for f in fs:
            if f.startswith("."): continue
            rel = os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, "/")
            if rel not in EXPECTED_FILES: orphans.append(rel)
    ck("осиротевших файлов протокола нет", not orphans, ",".join(orphans[:5]))
    _buf = _io.StringIO()
    with contextlib.redirect_stdout(_buf):
        rc_f = cmd_flow(argparse.Namespace())
    ck("flow графа протокола", rc_f == 0, (_buf.getvalue().strip().splitlines() or [""])[-1])
    d = load_dicts(); unknown = set()
    for base, _, files in os.walk(BOT):
        if "a2a" in base: continue
        for f in files:
            if f.endswith((".txt",".kv")):
                for code in re.findall(r"%[cgrs]\d+", read(os.path.join(base,f))):
                    if code not in d: unknown.add(code)
    ck("неизвестных кодов нет", not unknown, ",".join(sorted(unknown)))
    rc = cmd_manifest(argparse.Namespace(check=True))
    ck("манифест OK", rc == 0)
    allok = True
    quiet = getattr(a, "quiet", False)
    for name, ok, detail in checks:
        if not quiet: print(f"{'PASS' if ok else 'FAIL'}\t{name}\t{detail}")
        allok = allok and ok
    if getattr(a, "measure", False) and not quiet:
        print("ЗАМЕРЫ (оценка qwr-bytes/1, не счётчик платформы):")
        for rel in EXPECTED_FILES:
            p = os.path.join(ROOT, rel)
            if os.path.isfile(p): print(f"  {rel}\t{est_file(p)}")
    print("DOCTOR " + ("OK" if allok else "FAIL"))
    return 0 if allok else 1

# ---------- selftest ----------
# ---------- selftest v1.1 (22.3 synthetic repo; goldens 8, 11.7, 12.7, 17.12, 19.5) ----------
def _st_group_P(C):
    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run
    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv
    has_git = C.has_git; git_ok = C.git_ok; git_reason = C.git_reason
    # --- group P: P0 regression (этап 2) — негативные тесты, обязанные падать на b27 ---
    # P0-1/2: publish и lever читают реальное состояние из отчёта
    pr = mkrepo("p0pub"); run(pr, "init"); run(pr, "manifest", "--build", "26")
    run(pr, "claim", "--role", "PLN", "--owner", "pa")
    run(pr, "report", "--role", "WRK", "--owner", "pa", "--task", "T9500", "--result", "x",
        "--state", "КРАСНО", "--verdict", "ПУБЛИКОВАТЬ")
    rc, out = run(pr, "publish", "--api", "local")
    ck("P0-2 publish при КРАСНО отчёте отказывает", rc == 1, out)
    rc, out = run(pr, "lever", "--line", "РЫЧАГ: ПУБЛИКУЙ")
    ck("P0-2 рычаг ПУБЛИКУЙ не форсит ЗЕЛЕНО", rc == 1, out)
    run(pr, "report", "--role", "WRK", "--owner", "pa", "--task", "T9500", "--result", "x",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    mkcard(pr, "A9500", truth="emp", nov="knw", data="x\n1\n")
    run(pr, "journal", "--text", "этап T9500", "--by", "pa", "--role", "PLN", "--owner", "pa")
    rc, out = run(pr, "publish", "--api", "local")
    ck("P0-2 local честно: нет PUSH OK", rc == 0 and "PUSH OK" not in out and "пуш не выполнялся" in out, out)
    # P0-3: фиксация этапа обязательна
    pr3 = mkrepo("p0fix"); run(pr3, "init"); run(pr3, "manifest", "--build", "26")
    run(pr3, "report", "--role", "WRK", "--owner", "z", "--result", "x", "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    rc, out = run(pr3, "publish", "--api", "local")
    ck("P0-3 publish без фиксации этапа отказывает", rc == 1 and "фиксация" in out, out)
    # P0-3: precheck-самопроверка обязательна
    pr4 = mkrepo("p0self"); run(pr4, "init"); run(pr4, "manifest", "--build", "26")
    run(pr4, "claim", "--role", "PLN", "--owner", "z")
    run(pr4, "report", "--role", "WRK", "--owner", "z", "--result", "x", "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    w(pr4, "fixrealm/cards/A9502.md", "# A9502\nистина: emp\nновизна: knw\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента z\nверсия: QWR:t\n\n## Допущения\n\nнет\n")
    w(pr4, "fixrealm/data/A9502.tsv", "x\n1\n")
    with open(os.path.join(pr4, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"A9502\temp\tknw\tт\tпрогон\tfixrealm/cards/A9502.md\tfixrealm/data/A9502.tsv\t\tactive\tQWR:t\t{now()}\tz\n")
    run(pr4, "journal", "--text", "этап", "--by", "z", "--role", "PLN", "--owner", "z")
    rc, out = run(pr4, "publish", "--api", "local")
    ck("P0-3 publish без Самопроверки отказывает", rc == 1 and "Самопроверка" in out, out)
    # P0-1: merge без отчёта отказывает (общий гейт)
    pr6 = mkrepo("p0merge"); run(pr6, "init"); run(pr6, "manifest", "--build", "26")
    rc, out = run(pr6, "merge", "--api", "local")
    ck("P0-1 merge без зафиксированного отчёта отказывает", rc == 1 and "отчёт" in out, out)
    # P0-4/5/6/7/8/9/10/11 в общей песочнице
    p2 = mkrepo("p0guard"); run(p2, "init"); run(p2, "manifest", "--build", "26")
    run(p2, "claim", "--role", "PLN", "--owner", "pa")
    mkcard(p2, "A9500", truth="emp", nov="knw", data="x\n1\n")
    # P0-4: задача из замка, не из CLI
    run(p2, "claim", "--role", "WRK", "--owner", "po", "--task", "T9520")
    rc, out = run(p2, "guard", "--role", "WRK", "--owner", "po", "--paths", "qwr/bot/a2a/tasks/T9521.tsv",
                  "--intent", "append", "--task", "T9521")
    ck("P0-4 guard берёт задачу из замка, не из CLI", rc == 1 and "из замка" in out, out)
    run(p2, "release", "--role", "WRK", "--owner", "po", "--task", "T9520")
    # P0-5: роль и владелец обязательны
    rc, out = run(p2, "depend", "add", "--id", "A9500", "--base", "A9500", "--by", "x")
    ck("P0-5 depend без роли отказывает", rc == 1 and "обязательны" in out, out)
    rc, out = run(p2, "cascade", "--id", "A9500", "--verdict", "ref", "--by", "x")
    ck("P0-5 cascade без роли отказывает", rc == 1 and "обязательны" in out, out)
    rc, out = run(p2, "index", "append", "--row", "A9500\temp\tknw\tт\tпрогон\tcards/A9500.md\t\t\tactive\tQWR:t\t" + now() + "\tx")
    ck("P0-5 index append без роли отказывает", rc == 1 and "обязательны" in out, out)
    rc, out = run(p2, "journal", "--text", "x", "--by", "x")
    ck("P0-5 journal без роли отказывает", rc == 1 and "обязательны" in out, out)
    rc, out = run(p2, "branch", "new", "--point", "P95", "--question", "q", "--by", "x")
    ck("P0-5 branch без роли отказывает", rc == 1 and "обязательны" in out, out)
    rc, out = run(p2, "task", "new", "--id", "T9599", "--role", "PLN", "--block", "A9590-A9599",
                  "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
    ck("P0-5 task new без владельца отказывает", rc == 1 and "обязательны" in out, out)
    # P0-6: честные пути открыты (create CASCADE, append DEPEND)
    rc, out = run(p2, "guard", "--role", "PLN", "--owner", "pa", "--paths", "fixrealm/data/CASCADE-1.md", "--intent", "create")
    ck("P0-6 PLN создаёт CASCADE (честный путь открыт)", rc == 0, out)
    run(p2, "claim", "--role", "WRK", "--owner", "po")
    rc, out = run(p2, "guard", "--role", "WRK", "--owner", "po", "--paths", "fixrealm/DEPEND.tsv", "--intent", "append")
    ck("P0-6 WRK аппендит DEPEND (матрица покрыта)", rc == 0, out)
    run(p2, "release", "--role", "WRK", "--owner", "po")
    # P0-7: лимит по всем живым замкам, task-замок не обходит
    run(p2, "claim", "--role", "WRK", "--owner", "pb")
    run(p2, "claim", "--role", "EUR", "--owner", "pc")
    rc, out = run(p2, "claim", "--role", "WRK", "--owner", "pd", "--task", "T9570")
    ck("P0-7 четвёртый живой замок (task) отклонён", rc == 1 and "лимит" in out, out)
    run(p2, "release", "--role", "WRK", "--owner", "pb")
    run(p2, "release", "--role", "EUR", "--owner", "pc")
    # P0-8: prf не принимает свою done WRK как закрытую CHK
    mkcard(p2, "A9510", truth="prf", nov="knw", proof=True, data="x\n1\n")
    w(p2, "qwr/bot/a2a/tasks/T9510.tsv",
      json.dumps({"id": "T9510", "role": "WRK", "owner": "pa", "block": "A9510-A9510", "card": "A9510", "branch": "T9510"})
      + "\n" + f"{now()}\tpa\tdone\tA9510 проверено своим агентом\n")
    rc, out = run(p2, "cascade", "--id", "A9510", "--verdict", "prf", "--by", "pa", "--role", "PLN", "--owner", "pa")
    ck("P0-8 prf требует CHK другим агентом, не свою done WRK", rc == 1 and "другим агентом" in out, out)
    # P0-9: ref без контрпримера отказывает
    mkcard(p2, "A9511", truth="emp", nov="knw", data="x\n1\n")
    rc, out = run(p2, "cascade", "--id", "A9511", "--verdict", "ref", "--by", "pa", "--role", "PLN", "--owner", "pa")
    ck("P0-9 ref без артефакта-контрпримера отказывает", rc == 1 and "контрпример" in out, out)
    # P0-10: index emp->prf без основания отказывает
    mkcard(p2, "A9512", truth="emp", nov="knw", data="x\n1\n")
    rc, out = run(p2, "index", "append", "--role", "PLN", "--owner", "pa",
                  "--row", f"A9512\tprf\tknw\tт\tпрогон\tfixrealm/cards/A9512.md\tfixrealm/data/A9512.tsv\t\tactive\t{composite_ver()}\t{now()}\tpa")
    ck("P0-10 index emp->prf без доказательства+CHK отказывает", rc == 1, out)
    # P0-11: precheck eval-escape закрыт AST-интерпретатором
    w(p2, "fixrealm/data/esc.tsv", "x\n1\n")
    rc, out = run(p2, "precheck", "--data", "fixrealm/data/esc.tsv", "--predicate", "(1).__class__")
    ck("P0-11 precheck escape ().__class__ отклонён", rc == 1 and "ошибок 1" in out, out)


def _st_group_Q(C):
    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run
    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv
    has_git = C.has_git; git_ok = C.git_ok; git_reason = C.git_reason
    # --- group Q: P1 regression (этап 3) ---
    qr = mkrepo("p1reg"); run(qr, "init"); run(qr, "manifest", "--build", "26")
    qbig = "значение\tтест\n" + "".join(f"{i}\t{i*i}\n" for i in range(80))
    qfill = "пересказ: " + "слово " * 160 + "\n"
    qseed = "параметр: x=1\nэталон: e\nисточник: s\nалгоритм: a\nсложность: 1\nдиапазон: n<=10\n"
    # P1-12 дрейф по содержимому карточек
    mkcard(qr, "A9600", truth="emp", nov="knw", data=qbig, extra=qfill)
    run(qr, "index", "check")
    w(qr, "fixrealm/cards/A9600.md", rd(qr, "fixrealm/cards/A9600.md").replace("истина: emp", "истина: hyp"))
    rc, out = run(qr, "slice")
    ck("P1-12 дрейф ловится по содержимому карточек", rc == 0 and json.loads(out).get("drift", 0) >= 1, out)
    # P1-13 ready исключает замороженные ветки
    run(qr, "claim", "--role", "PLN", "--owner", "qa")
    run(qr, "task", "new", "--id", "T9601", "--role", "PLN", "--owner", "qa", "--block", "A9601-A9610",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9601")
    run(qr, "park", "set", "--branch", "B9601", "--reason", "тупик")
    rc, out = run(qr, "slice")
    ck("P1-13 slice.ready исключает замороженные ветки", rc == 0 and "T9601" not in json.loads(out).get("ready", []), out)
    # P1-14 lint не падает IndexError на короткой строке
    w(qr, "fixrealm/cards/A9602.md", "# A9602\n\nфраза: тест\nистина: hyp\nновизна: unc\n" + qseed)
    w(qr, "fixrealm/data/V9602.md", "# V9602\ncid: A9602\nтело\n")
    with open(os.path.join(qr, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write("A9602\thyp\tunc\n")
    rc, out = run(qr, "lint")
    ck("P1-14 lint не падает IndexError на короткой строке", rc == 1 and "колонки" in out and "Traceback" not in out, out[:200])
    # P1-15 строка INDEX не 12 колонок
    rc, out = run(qr, "index", "append", "--row", "A9603\temp\tknw", "--role", "PLN", "--owner", "qa")
    ck("P1-15 строка INDEX не 12 колонок отклонена", rc == 1 and "12 колонок" in out, out)
    # P1-16 LaTeX
    mkcard(qr, "A9604", truth="hyp", nov="unc", data=None, extra="формула: $x^2$ + y\n")
    rc, out = run(qr, "lint")
    ck("P1-16 lint ловит LaTeX", rc == 1 and "LaTeX" in out, out)
    # P1-16 цикл DEPEND
    mkcard(qr, "A9605", truth="hyp", nov="unc", data=None, extra=qseed)
    mkcard(qr, "A9606", truth="hyp", nov="unc", data=None, extra=qseed)
    run(qr, "depend", "add", "--id", "A9605", "--base", "A9606", "--role", "PLN", "--owner", "qa")
    run(qr, "depend", "add", "--id", "A9606", "--base", "A9605", "--role", "PLN", "--owner", "qa")
    rc, out = run(qr, "lint")
    ck("P1-16 lint ловит цикл DEPEND", rc == 1 and "цикл DEPEND" in out, out)
    # P1-17 flow видит GOTO внутри IF
    w(qr, "qwr/bot/mod/zztest.txt", "SUB X\nDIM x\nIF cond THEN GOTO NOWHERE\nRETURN\n")
    rc, out = run(qr, "flow")
    ck("P1-17 flow видит GOTO внутри IF", rc == 1 and "без метки" in out, "распознан" if rc == 1 else out[:80])
    os.remove(os.path.join(qr, "qwr", "bot", "mod", "zztest.txt"))
    # P1-18 cost 0 / потолок выше жёсткого максимума
    rc, out = run(qr, "task", "new", "--id", "T9607", "--role", "PLN", "--owner", "qa", "--block", "A9607-A9610",
        "--cost", "0", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9607")
    ck("P1-18 задача с нулевой оценкой отклонена", rc == 1, out)
    rc, out = run(qr, "task", "new", "--id", "T9608", "--role", "PLN", "--owner", "qa", "--block", "A9608-A9610",
        "--cost", "1e6", "--ceiling", "1e30", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9608")
    ck("P1-18 потолок выше жёсткого максимума отклонён", rc == 1 and "жёсткого" in out, out)
    # P1-19 report state/verdict/reason/exact-source
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест")
    ck("P1-19 отчёт без состояния отклонён", rc == 1 and "СОСТОЯНИЕ" in out, out)
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--reason", "один два три четыре пять шесть семь восемь девять десять одиннадцать")
    ck("P1-19 причина вердикта >10 слов отклонена", rc == 1 and "10 слов" in out, out)
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--exact", "100")
    ck("P1-19 точный расход без источника отклонён", rc == 1 and "источник" in out, out)
    # P1-20 предметный бюджет не выше входа
    run(qr, "ceiling", "set", "--key", "tokens", "--value", "max", "--role", "PLN", "--owner", "qa")
    rc, out = run(qr, "budget", "--task", "T9601")
    ck("P1-20 предметный бюджет не выше входа 18000", rc == 0 and json.loads(out).get("budget", 99999) <= 18000, out)
    # P1-21 ветка returned
    rc, out = run(qr, "branch", "new", "--point", "B9609", "--role", "PLN", "--owner", "qa",
        "--question", "q", "--status", "returned", "--by", "qa")
    ck("P1-21 ветка со статусом returned принимается", rc == 0, out)
    # P1-22 свежий след на чужой задаче не держит замок
    w(qr, "qwr/bot/a2a/tasks/T9608.tsv", "ts\towner\tstatus\tnote\n")
    with open(os.path.join(qr, "qwr", "bot", "a2a", "tasks", "T9608.tsv"), "a", encoding="utf-8") as f:
        f.write(f"{now()}\tghost\twork\tслед на другой задаче\n")
    w(qr, "qwr/bot/a2a/locks/T9601.json", json.dumps({"role": "WRK", "owner": "ghost", "task": "T9601", "epoch": 1, "born_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")}))
    rc, out = run(qr, "release", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--stale")
    ck("P1-22 свежий след на чужой задаче не держит замок", rc == 0, out)
    # P1-22 продление аренды при активности
    w(qr, "qwr/bot/a2a/locks/T9601.json", json.dumps({"role": "WRK", "owner": "qa", "task": "T9601", "epoch": 2, "born_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")}))
    run(qr, "task", "status", "--id", "T9601", "--status", "work", "--role", "WRK", "--owner", "qa", "--note", "активность")
    _lk = json.loads(rd(qr, "qwr/bot/a2a/locks/T9601.json"))
    ck("P1-22 аренда продлевается при активности", age_min(_lk["born_at"]) < 1, str(_lk["born_at"]))
    # P1-26 распознавание версии git
    ck("P1-26 git<2.28 распознаётся", not _git_version_ok("git version 2.20.0") and _git_version_ok("git version 2.39.5"), "")
    # P1-27 только предметный слой %s
    w(qr, "qwr/bot/dict/common.kv", "%c1 подсадка\n")
    rc, out = run(qr, "dict", "load", "--codes", "%c1")
    ck("P1-27 слой %c не принимается (только %s)", rc == 1 and "%c1" in out, out)
    run(qr, "release", "--role", "PLN", "--owner", "qa")
```

## Футер

```json
{"part": 4, "of": 5, "composite": "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31", "files": [{"path": "qwr/bot/bin/qwr.py", "frag": [2, 3], "bytes": 293465, "sha256": "3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b"}], "prev": "QWR_v1.1_MONVOL3.md", "next": "QWR_v1.1_MONVOL5.md"}
```
