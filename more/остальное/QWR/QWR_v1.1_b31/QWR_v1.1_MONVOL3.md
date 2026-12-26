# QWR v1.1 — МОНОЛИТ, ЧАСТЬ 3 ИЗ 5
НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ. Только анализ.
composite: QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31 | байт: 111194 | предел: 200000 | цель: 150000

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
| qwr/bot/bin/qwr.py | 293465 | 3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b | 1/3 |

## Тела файлов

### Файл `qwr/bot/bin/qwr.py` ЧАСТЬ 1/3
```python
#!/usr/bin/env python3
# QWR v1.1 — protocol tools. Subject-neutral. Stdlib only. Edited from b25, not rewritten.
# Token estimate: qwr-bytes/1 (Cyrillic 4.4 B/tok, other 3.6). ESTIMATE, not a platform counter.
import argparse, base64, hashlib, json, os, re, sys, time, datetime, math, glob
import urllib.request, urllib.error

def find_root(cli=None):
    if cli: return os.path.abspath(cli)
    if os.environ.get("QWR_ROOT"): return os.path.abspath(os.environ["QWR_ROOT"])
    p = os.path.abspath(os.getcwd())
    while True:
        if os.path.isfile(os.path.join(p, "qwr", "bot", "GATE.txt")): return p
        np = os.path.dirname(p)
        if np == p: break
        p = np
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

ROOT = find_root()
BOT = os.path.join(ROOT, "qwr", "bot")
FIX = os.environ.get("QWR_FIXREALM") or os.path.join(ROOT, "fixrealm")
COMPOSITE = "QWR:ALV-1.1_PPV-1.1_TAV-1.1"
VERSION = "1.1"
# Hard overhead limits — NEVER raised (blocks 7, 13.1, 17.1, 24.1). EDT-only change.
LIMITS = {"gate":3000,"card":800,"role":2500,"needs":6000,"slice":1500,"decode":500,"input":18000,"input_target":12000}
# Hard safety ceilings + economic defaults. Soft subject budget lives in a2a/ceiling.tsv (17.1).
CEILINGS = {"ops":1e7,"ops_hard_max":2e7,"sec":120,"mem_mb":512,"out_mb":5,"cheap":1e5,
            "khi_max":12,"lease_min":60,"agents_max":3,"cnd_depth":3,"assume_open":5,
            "cnd_share":0.30,"cnd_share_min_cards":10,"branch_depth":4,"branch_returns":3,
            "assume_deadline":5,"lit_threshold":1,"syn_cards":8,"subject_default":8000,
            "window_tokens":200000,"reserve_tokens":20000,"auto_window_h":24,"auto_per_branch":3,
            "stages_no_shift_park":3,"no_shift_ban":2}
HARD_KEYS = set(LIMITS) | {"mem_mb","out_mb","agents_max","sec","ops_hard_max","stage_push"}
# Canonical fork — single source (blocks 3.2, 20.2, 24.2). DSL state.FORK mirrors this order.
FORK_ORDER = ["CHK","LIT","PLN","AUD","EUR","WRK","SYN","IDE"]
TRUTHS = {"def","prf","emp","hyp","opn","ref","ann"}
NOVELTY = {"cls","knw","nfd","unc"}
# Analysis artifacts never committed to the live repo (22.5).
ANALYSIS_PATTERNS = ["*MONOLITH*.md","*MONVOL*.md","CHANGELOG.md","REMOVED.txt","MEASURE*.md","*.analysis.md"]
RESERVED_BLOCK = (9001, 9099)

def est_text(s):
    cy = sum(1 for ch in s if "\u0400" <= ch <= "\u04FF")
    other_bytes = len(s.encode("utf-8")) - cy*2
    return int(math.ceil(cy*2/4.4 + other_bytes/3.6))

def est_file(p):
    with open(p, "r", encoding="utf-8") as f: return est_text(f.read())

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def append(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", encoding="utf-8") as f: f.write(s)

# ---------- manifest ----------
# Explicit v1.1 delivery composition (1.3 orphan detection, 22.5 analysis exclusion).
EXPECTED_FILES = ["README.md", "SELFTEST.md", ".gitignore", "qwr/GUIDE.md", "qwr/HANDBOOK.md", "qwr/bot/GATE.txt", "qwr/bot/dict/subject.kv", "qwr/bot/roles/PLN.txt", "qwr/bot/roles/WRK.txt", "qwr/bot/roles/EUR.txt", "qwr/bot/roles/CHK.txt", "qwr/bot/roles/LIT.txt", "qwr/bot/roles/IDE.txt", "qwr/bot/roles/SYN.txt", "qwr/bot/roles/AUD.txt", "qwr/bot/roles/EDT.txt", "qwr/bot/mod/state.txt", "qwr/bot/mod/lock.txt", "qwr/bot/mod/tang.txt", "qwr/bot/mod/life.txt", "qwr/bot/mod/fix.txt", "qwr/bot/mod/report.txt", "qwr/bot/mod/push.txt", "qwr/bot/mod/check.txt", "qwr/bot/mod/econ.txt", "qwr/bot/mod/lever.txt", "qwr/bot/mod/lazy.txt", "qwr/bot/mod/needs.txt", "qwr/bot/mod/boot.txt", "qwr/bot/mod/assume.txt", "qwr/bot/mod/branch.txt", "qwr/bot/mod/seed.txt", "qwr/bot/mod/intake.txt", "qwr/bot/bin/qwr.py"]
SCOPE = EXPECTED_FILES

def scope_files():
    out = []
    for pat in SCOPE:
        full = os.path.join(ROOT, pat)
        if any(c in pat for c in "*?"):
            out += [os.path.relpath(x, ROOT).replace(os.sep,"/") for x in glob.glob(full)]
        elif os.path.isfile(full):
            out.append(pat)
    return sorted(set(out))

def cmd_manifest(a):
    mp = os.path.join(ROOT, "MANIFEST.json")
    old = {}
    if os.path.isfile(mp):
        try: old = json.loads(read(mp))
        except Exception: old = {}
    files = {}
    broken = []
    for rel in scope_files():
        fp = os.path.join(ROOT, rel)
        if not os.path.isfile(fp): broken.append(rel + " (нет файла)"); continue
        data = open(fp, "rb").read()
        if len(data) == 0: broken.append(rel + " (пустой/обрезанный)"); continue
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "tokens_est": est_text(data.decode("utf-8"))}
    if a.check:
        # 1.1: CORRUPT = files missing/broken/truncated -> report and exit.
        #      UPDATE = hashes/version/composition diverged -> normal event, upgrade.
        gone = [rel + " (нет файла)" for rel in old.get("files", {}) if not os.path.isfile(os.path.join(ROOT, rel))]
        missing_exp = [rel + " (нет файла)" for rel in EXPECTED_FILES if not os.path.isfile(os.path.join(ROOT, rel))]
        if broken or gone or missing_exp:
            print("CORRUPT: " + "; ".join(sorted(set(broken + gone + missing_exp))) + " — отчёт с причиной, записей не делать, выход"); return 1
        if not old:
            print("UPDATE: MANIFEST.json отсутствует — штатное обновление, выполняй upgrade"); return 3
        bad = []
        for rel, meta in old.get("files", {}).items():
            data = open(os.path.join(ROOT, rel), "rb").read()
            if hashlib.sha256(data).hexdigest() != meta["sha256"]: bad.append(rel + " (хэш)")
        for rel in files:
            if rel not in old.get("files", {}): bad.append(rel + " (новый файл)")
        if old.get("composite") != COMPOSITE: bad.append("версия " + str(old.get("composite")) + " -> " + COMPOSITE)
        ver = f'{old.get("composite",COMPOSITE)}_b{old.get("build",0)}'
        if bad:
            print("UPDATE: " + "; ".join(bad) + " — штатное событие, выполняй upgrade"); return 3
        print(f"VER {ver} | MANIFEST OK"); return 0
    build = int(getattr(a, "build", None) or 0) or int(old.get("build", 0)) + 1
    man = {"protocol":"QWR","version":VERSION,"composite":COMPOSITE,"build":build,
           "estimator":"qwr-bytes/1 (оценка)","built_at":now(),
           "scope":SCOPE,"exclude":["qwr/bot/a2a","fixrealm","qwr/quarantine"],
           "limits":LIMITS,"ceilings":CEILINGS,"files":files}
    write(mp, json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    print(f"VER {COMPOSITE}_b{build} | MANIFEST BUILT files={len(files)}")
    return 0

# ---------- tokens ----------
def cmd_tokens(a):
    if a.sub == "est":
        try:
            import tiktoken; enc = tiktoken.get_encoding("cl100k_base")
        except Exception:
            enc = None
        total = 0
        for p in a.files:
            fp = p if os.path.isabs(p) else os.path.join(ROOT, p)
            t = len(enc.encode(read(fp))) if enc else est_file(fp); total += t
            print(f"{p}\t{t}")
        tag = "(точно tiktoken)" if enc else "(оценка qwr-bytes/1)"
        print(f"ИТОГО\t{total}\t{tag}")
        return 0
    return 2

# ---------- dict ----------
SUBJ_RE = re.compile(r"^%([cgrs])(\d+)$")
def load_dicts():
    d = {}
    # P1-27: слои %c/%g/%r удалены; единственный словарь — предметный %s (TERMS.md)
    tp = os.path.join(FIX, "TERMS.md")
    if os.path.isfile(tp):
        txt = read(tp)
        m = re.search(r"DICT:BEGIN-->(.*?)<!--DICT:END", txt, re.S)
        block = m.group(1) if m else ""
        for line in block.splitlines():
            line = line.strip()
            if not line or line.startswith("#"): continue
            code, _, key = line.partition(" ")
            if SUBJ_RE.match(code) and code.startswith("%s"): d[code] = key
    return d

def cmd_dict(a):
    d = load_dicts()
    if a.sub == "load":
        codes = [c.strip() for c in a.codes.split(",") if c.strip()]
        out = []
        for c in codes:
            if c not in d:
                print(f"НЕИЗВЕСТНЫЙ КОД {c}"); return 1
            out.append(f"{c} {d[c]}")
        text = "\n".join(out)
        if est_text(text) > LIMITS["decode"]:
            print("ПРЕВЫШЕН БЮДЖЕТ РАСШИФРОВКИ 500: сузь список кодов"); return 1
        print(text); return 0
    if a.sub == "lint":
        txt = read(a.file) if os.path.isfile(a.file) else a.file
        codes = set(re.findall(r"%[a-z]\d+", txt))
        unknown = sorted(c for c in codes if c not in d)
        if unknown:
            print("НЕИЗВЕСТНЫЕ КОДЫ: " + ",".join(unknown)); return 1
        print(f"OK кодов={len(codes)} неизвестных=0"); return 0
    if a.sub == "show":
        print("словарь целиком в контекст не грузится; используй dict load --codes"); return 2
    return 2

# ---------- card / need ----------
def card_text(role):
    p = os.path.join(BOT, "roles", role + ".txt")
    if not os.path.isfile(p): return None
    txt = read(p)
    m = re.search(r"CARD:BEGIN\n(.*?)CARD:END", txt, re.S)
    return m.group(1).strip() if m else None

def cmd_card(a):
    c = card_text(a.role)
    if c is None:
        print(f"НЕТ КАРТОЧКИ РОЛИ {a.role}"); return 1
    t = est_text(c)
    if t > LIMITS["card"]:
        print(f"КАРТОЧКА {a.role} ПРЕВЫШАЕТ 800: {t}"); return 1
    print(c); return 0

def parse_card_field(c, key):
    m = re.search(rf"^{key}=(.*)$", c, re.M)
    return m.group(1).strip() if m else ""

def cmd_need(a):
    c = card_text(a.role)
    if c is None: print("НЕТ КАРТОЧКИ"); return 1
    if a.lazy:
        lp = os.path.join(BOT, "mod", "lazy.txt")
        print(read(lp) if os.path.isfile(lp) else "lazy.txt не поставлен"); return 0
    needs = parse_card_field(c, "needs").split(",")
    manp = os.path.join(ROOT, "MANIFEST.json")
    man = json.loads(read(manp)) if os.path.isfile(manp) else {"files":{}}
    total = 0
    for n in needs:
        n = n.strip()
        if not n: continue
        rel = f"qwr/bot/mod/{n}.txt"
        t = man.get("files", {}).get(rel, {}).get("tokens_est")
        if t is None and os.path.isfile(os.path.join(ROOT, rel)): t = est_file(os.path.join(ROOT, rel))
        t = t or 0; total += t
        print(f"{rel}\t{t}")
    print(f"ИТОГО needs\t{total}\tлимит {LIMITS['needs']}")
    return 0 if total <= LIMITS["needs"] else 1

# ---------- helpers: state ----------
import shutil, subprocess, tempfile

def locks_dir(): return os.path.join(BOT, "a2a", "locks")
def tasks_dir(): return os.path.join(BOT, "a2a", "tasks")

def parse_ts(t):
    try: return datetime.datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except Exception: return None

def age_min(t):
    dt = parse_ts(t)
    if not dt: return 1e9
    return (datetime.datetime.now(datetime.timezone.utc) - dt).total_seconds()/60.0

def fresh_trace(owner, task=None):
    """22.2 / P1-22: свежий след владельца по СВОЕЙ задаче (не по всем), хвосты файлов."""
    cutoff = 60.0
    td = tasks_dir()
    if os.path.isdir(td):
        files = [task + ".tsv"] if task else [f for f in os.listdir(td) if f.endswith(".tsv")]
        for f in files:
            p = os.path.join(td, f)
            if not os.path.isfile(p): continue
            if (time.time() - os.path.getmtime(p)) > cutoff * 60: continue
            for line in tail_lines(p, 8):
                parts = line.split("\t")
                if len(parts) >= 2 and parts[1] == owner and age_min(parts[0]) <= cutoff: return True
    ib = os.path.join(BOT, "a2a", "inbox.jsonl")
    if os.path.isfile(ib) and (time.time() - os.path.getmtime(ib)) <= cutoff * 60:
        for line in tail_lines(ib, 64):
            try: m = json.loads(line)
            except Exception: continue
            if m.get("from") == owner and age_min(m.get("at", "")) <= cutoff: return True
    return False

def tail_lines(p, n):
    """Read last n lines by seeking from EOF (22.2 speed)."""
    try:
        with open(p, "rb") as f:
            f.seek(0, 2); size = f.tell()
            f.seek(max(0, size - 65536))
            data = f.read().decode("utf-8", "replace")
        return [l for l in data.splitlines() if l.strip()][-n:]
    except Exception:
        return []

def read_locks():
    out = []
    ld = locks_dir()
    if os.path.isdir(ld):
        for f in sorted(os.listdir(ld)):
            if not f.endswith(".json"): continue
            try: m = json.loads(read(os.path.join(ld, f)))
            except Exception: continue
            m["_file"] = f; out.append(m)
    return out

def read_locks_remote():
    """19.4: slice/claim in github mode read locks remotely. Returns (locks, ok)."""
    entries = gh_list("qwr/bot/a2a/locks")
    if entries is None: return [], False
    out = []
    ok = True
    for e in entries:
        if not e.get("name", "").endswith(".json"): continue
        st, m, _ = gh_get_file("qwr/bot/a2a/locks/" + e["name"])
        if st == 200 and isinstance(m, dict):
            m["_file"] = e["name"]; out.append(m)
        elif st == 0:
            ok = False
    return out, ok

def locks_any(api):
    if api == "github":
        remote, ok = read_locks_remote()
        if ok: return remote, "github"
        return read_locks(), "local-fallback"
    return read_locks(), "local"

def lock_live(m):
    return age_min(m.get("born_at","")) <= 60 or fresh_trace(m.get("owner",""), m.get("task") or None)

def task_meta(tid):
    p = os.path.join(tasks_dir(), tid + ".tsv")
    if not os.path.isfile(p): return None
    lines = read(p).splitlines()
    if not lines: return None
    try: return json.loads(lines[0])
    except Exception: return None

def task_status(tid):
    p = os.path.join(tasks_dir(), tid + ".tsv")
    if not os.path.isfile(p): return None
    lines = [l for l in read(p).splitlines()[1:] if l.strip()]
    if not lines: return "ready"
    return lines[-1].split("\t")[2] if len(lines[-1].split("\t")) >= 3 else "ready"

def all_tasks():
    td = tasks_dir(); out = []
    if os.path.isdir(td):
        for f in sorted(os.listdir(td)):
            if f.endswith(".tsv"):
                tid = f[:-4]; m = task_meta(tid)
                if m: m["status"] = task_status(tid); out.append(m)
    return out

def index_rows():
    p = os.path.join(FIX, "INDEX.tsv")
    rows = {}
    if os.path.isfile(p):
        for line in read(p).splitlines()[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            if len(c) >= 3: rows[c[0]] = c
    return rows

def park_state():
    p = os.path.join(BOT, "a2a", "park.tsv")
    out = {}
    if os.path.isfile(p):
        for line in read(p).splitlines()[1:]:
            c = line.split("\t")
            if len(c) >= 2: out[c[0]] = {"status": c[1], "reason": c[2] if len(c)>2 else "", "at": c[3] if len(c)>3 else ""}
    return out

def cmd_slice(a):
    sl = slice_dict(getattr(a, "api", None))
    ready = sl["ready"]
    sl["ready"] = ready[:20]
    text = json.dumps(sl, ensure_ascii=False)
    if est_text(text) > LIMITS["slice"]:
        sl["ready"] = ready[:5]; sl["_narrowed"] = True
        text = json.dumps(sl, ensure_ascii=False)
    print(text)
    return 0

def composite_ver():
    mp = os.path.join(ROOT, "MANIFEST.json")
    if os.path.isfile(mp):
        m = json.loads(read(mp)); return f'{m.get("composite",COMPOSITE)}_b{m.get("build",0)}'
    return COMPOSITE + "_b0"

# ---------- github api ----------
# QWR_API_URL overrides the base (selftest mock-API, block 19.5). Default: real GitHub.
def gh(method, path, body=None):
    tok = os.environ.get("QWR_TOKEN")
    if not tok: raise RuntimeError("QWR_TOKEN не задан")
    repo = os.environ.get("QWR_REPO")
    base = os.environ.get("QWR_API_URL", "https://api.github.com").rstrip("/")
    url = f"{base}/repos/{repo}/contents/{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Accept", "application/vnd.github+json")
    try:
        r = urllib.request.urlopen(req, timeout=30)
        return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try: payload = json.load(e)
        except Exception: payload = {}
        return e.code, payload
    except Exception as e:
        return 0, {"error": str(e)}

def gh_get_file(rel):
    """GET contents -> (status, decoded_json_or_text, sha). 19.1/19.2/19.3."""
    st, m = gh("GET", rel)
    if st != 200: return st, None, None
    raw = base64.b64decode(m.get("content", "")).decode("utf-8")
    try: return st, json.loads(raw), m.get("sha")
    except Exception: return st, raw, m.get("sha")

def gh_list(rel):
    st, m = gh("GET", rel)
    if st == 200 and isinstance(m, list): return m
    if st == 404: return []
    return None

def b64(s):
    return base64.b64encode(s.encode("utf-8")).decode()

# ---------- claim / release ----------
def lock_path(role, owner, task=None):
    if task: return os.path.join(locks_dir(), task + ".json")
    c = card_text(role) or ""
    tmpl = parse_card_field(c, "claim")
    if tmpl:
        rel = tmpl.replace("{owner}", owner)
        return os.path.join(ROOT, rel)
    return os.path.join(locks_dir(), f"{role}-{owner}.json")

def cmd_claim(a):
    role, owner = a.role, a.owner
    lp = lock_path(role, owner, a.task)
    content = {"role": role, "owner": owner, "task": a.task or "", "born_at": now(), "epoch": 1, "ver": composite_ver()}
    if a.api == "github":
        # 19.1/19.3/6.5: remote is the atomic arbiter; local mirror = same truth.
        rel = os.path.relpath(lp, ROOT).replace(os.sep, "/")
        remote, ok = read_locks_remote()
        if not ok:
            print("0 сеть API недоступна, захват не подтверждён"); return 2
        live = [m for m in remote if lock_live(m)]
        if len(live) >= CEILINGS["agents_max"]:
            print("422 лимит три агента"); return 1
        body = {"message": f"claim {role} {owner}", "content": b64(json.dumps(content, ensure_ascii=False))}
        st, _ = gh("PUT", rel, body)
        if st == 201:
            content["api"] = "github"
            write(lp, json.dumps(content, ensure_ascii=False))  # 19.1 local mirror
            print("201"); return 0
        if st in (422, 409):
            # 19.3: abandoned lock (>60 min, no fresh trace) takeover in github branch.
            st2, old, sha = gh_get_file(rel)
            if st2 == 200 and isinstance(old, dict) and age_min(old.get("born_at", "")) > 60 \
                    and not fresh_trace(old.get("owner", "")):
                dst, _ = gh("DELETE", rel, {"message": f"stale release {role}", "sha": sha})
                if dst in (200, 404):
                    content["epoch"] = int(old.get("epoch", 1)) + 1
                    content["api"] = "github"
                    st3, _ = gh("PUT", rel, {"message": f"claim {role} {owner} stale-takeover",
                                             "content": b64(json.dumps(content, ensure_ascii=False))})
                    if st3 == 201:
                        write(lp, json.dumps(content, ensure_ascii=False))
                        append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                            {"from": "system", "to": old.get("owner", ""), "kind": "stale_release",
                             "text": f"замок {role} брошен, снят {owner}, эпоха {content['epoch']}", "at": now()},
                            ensure_ascii=False) + "\n")
                        if a.task:
                            append(os.path.join(tasks_dir(), a.task + ".tsv"),
                                   f"{now()}\t{owner}\tready\tзамок брошен снят, эпоха+1\n")
                        print("201 снятие брошенного"); return 0
            print(f"{st} занято"); return 1
        print(f"{st} ошибка запроса"); return 2
    # local atomic O_EXCL
    live = [m for m in read_locks() if lock_live(m)]
    if len(live) >= CEILINGS["agents_max"]:
        print("422 лимит три агента"); return 1
    os.makedirs(os.path.dirname(lp), exist_ok=True)
    try:
        fd = os.open(lp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "w") as f: json.dump(content, f, ensure_ascii=False)
        print("201"); return 0
    except FileExistsError:
        try: old = json.loads(read(lp))
        except Exception: old = {}
        if age_min(old.get("born_at","")) > 60 and not fresh_trace(old.get("owner",""), old.get("task") or None):
            append(os.path.join(BOT,"a2a","inbox.jsonl"), json.dumps({"from":"system","to":old.get("owner",""),"kind":"stale_release","text":f"замок {role} брошен, снят {owner}","at":now()}, ensure_ascii=False)+"\n")
            content["epoch"] = int(old.get("epoch",1)) + 1
            write(lp, json.dumps(content, ensure_ascii=False))
            print("201 снятие брошенного"); return 0
        print("422 занято"); return 1

def cmd_release(a):
    lp = lock_path(a.role, a.owner, a.task)
    api = getattr(a, "api", "local")
    if api == "github":
        # 19.2: DELETE contents with prior GET sha; without this locks never clear.
        rel = os.path.relpath(lp, ROOT).replace(os.sep, "/")
        st, old, sha = gh_get_file(rel)
        if st == 0: print("0 сеть API недоступна"); return 2
        if st == 404:
            if os.path.isfile(lp): os.remove(lp)
            print("200 освобождён (замка нет)"); return 0
        if st != 200: print(f"{st} ошибка GET замка"); return 1
        if not isinstance(old, dict): print("1 замок не dict, освобождение не подтверждено"); return 1
        if old.get("owner") != a.owner:
            if not a.stale: print("403 чужой живой замок не снимать"); return 1
            if age_min(old.get("born_at", "")) <= 60 or fresh_trace(old.get("owner", ""), old.get("task") or None):
                print("403 замок жив, не брошен"); return 1
            append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                {"from": "system", "to": old.get("owner", ""), "kind": "stale_release",
                 "text": f"замок снят {a.owner}", "at": now()}, ensure_ascii=False) + "\n")
        dst, _ = gh("DELETE", rel, {"message": f"release {a.role} {a.owner}", "sha": sha})
        if dst not in (200, 404): print(f"{dst} ошибка DELETE"); return 1
        if os.path.isfile(lp): os.remove(lp)  # mirror follows remote truth
        print("200 освобождён"); return 0
    if not os.path.isfile(lp): print("404 нет замка"); return 1
    old = json.loads(read(lp))
    if old.get("owner") != a.owner:
        if not a.stale: print("403 чужой живой замок не снимать"); return 1
        if age_min(old.get("born_at","")) <= 60 or fresh_trace(old.get("owner",""), old.get("task") or None):
            print("403 замок жив, не брошен"); return 1
        append(os.path.join(BOT,"a2a","inbox.jsonl"), json.dumps({"from":"system","to":old.get("owner",""),"kind":"stale_release","text":f"замок снят {a.owner}","at":now()}, ensure_ascii=False)+"\n")
    os.remove(lp); print("200 освобождён"); return 0

# ---------- guard ----------
def match_globs(path, patterns):
    import fnmatch
    for pat in patterns:
        pat = pat.strip()
        if not pat: continue
        if fnmatch.fnmatch(path, pat) or path == pat:
            return True
    return False

def cmd_guard(a):
    paths = [p.strip() for p in a.paths.split(",") if p.strip()]
    rc, msg = guard_check(a.role, a.owner, paths, a.intent, getattr(a, "task", None), getattr(a, "content_file", None), getattr(a, "api", None))
    print(msg)
    return rc

def block_numbers(blk):
    nums = set()
    for part in blk.split(","):
        part = part.strip()
        m = re.match(r"A?(\d+)-A?(\d+)$", part)
        if m: nums.update(range(int(m.group(1)), int(m.group(2))+1))
        else:
            m2 = re.match(r"A?(\d+)$", part)
            if m2: nums.add(int(m2.group(1)))
    return nums

# ---------- task ----------
def cmd_task(a):
    if a.sub == "new":
        if a.role != "PLN": print("1 задачи создаёт только PLN"); return 1
        rc = _guard_write(a, [f"qwr/bot/a2a/tasks/{a.id}.tsv", "qwr/bot/a2a/ledger.tsv"], "create")
        if rc: return rc
        try: cost_v = float(a.cost)
        except Exception: cost_v = -1
        if cost_v <= 0: print("1 задача без положительной оценки стоимости не создаётся"); return 1
        ceiling = float(a.ceiling) if a.ceiling else CEILINGS["ops"]
        if ceiling > CEILINGS["ops_hard_max"]: print("1 потолок выше жёсткого максимума операций"); return 1
        if cost_v > ceiling:
            print(f"1 отклонено: оценка {a.cost} выше потолка {ceiling:.0e}, требуется декомпозиция"); return 1
        if not (a.artifact and a.accept and a.question and a.block):
            print("1 нужны artifact accept question block"); return 1
        # 3.3/11.1: big enumeration on unpaid novelty debt is forbidden until LIT verdict
        card = getattr(a, "card", None)
        if card and cost_v > CEILINGS["cheap"]:
            c = index_rows().get(card)
            if c is None: print("1 нет карточки " + card); return 1
            cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
            floor = card_field(read(cp), "пол") if cp and os.path.isfile(cp) else ""
            if c[2] == "unc" or "долг LIT" in floor:
                print("1 большой перебор запрещён до вердикта LIT (долг новизны)"); return 1
        # 23.2: systematic estimate/fact divergence >2x = planning defect, record to AUD
        branch = a.branch or a.id
        ratios = []
        for n, p in _cost_files():
            kv = _ceil_kv(p)
            if kv.get("ветка") != branch: continue
            try:
                e, f = float(kv.get("ops_est", 0)), float(kv.get("ops_fact", 0))
                if e > 0: ratios.append(f / e)
            except Exception: pass
        if ratios:
            avg = sum(ratios) / len(ratios)
            if avg > 2 or avg < 0.5:
                append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                    {"from": "system", "to": "AUD", "kind": "defect",
                     "text": f"калибровка ветки {branch}: оценка/факт {avg:.2f} — дефект планирования", "at": now()},
                    ensure_ascii=False) + "\n")
                print("ВНИМАНИЕ: калибровка ветки расходится >2x — учти факты прошлых этапов (23.2)")
        meta = {"id":a.id,"role":a.role,"owner":a.owner,"block":a.block,"cost_ops":a.cost,
                "mem_mb":a.mem or 512,"ceiling_ops":ceiling,"artifact":a.artifact,"accept":a.accept,
                "question":a.question,"branch":a.branch or a.id,"ver":composite_ver(),"at":now()}
        tp = os.path.join(tasks_dir(), a.id + ".tsv")
        if os.path.isfile(tp): print("1 задача уже есть"); return 1
        write(tp, json.dumps(meta, ensure_ascii=False) + "\n" + f"{now()}\t{a.owner}\tready\tсоздана\n")
        append(os.path.join(BOT,"a2a","ledger.tsv"), f"{a.id}\t{a.role}\t{a.owner}\t{a.block}\t{a.cost}\t{a.mem or 512}\t{a.artifact}\tready\t{composite_ver()}\t{now()}\n")
        print(f"201 {a.id} создана"); return 0
    if a.sub == "status":
        meta = task_meta(a.id)
        if not meta: print("1 нет задачи"); return 1
        held = any(m.get("task")==a.id and m.get("owner")==a.owner for m in read_locks())
        if not held: print("1 нет захвата задачи"); return 1
        rc = _guard_write(a, [f"qwr/bot/a2a/tasks/{a.id}.tsv"], "append", task=a.id)
        if rc: return rc
        append(os.path.join(tasks_dir(), a.id + ".tsv"), f"{now()}\t{a.owner}\t{a.status}\t{a.note or ''}\n")
        _renew_lease(a.owner, a.id)
        print("200 статус записан"); return 0
    if a.sub == "get":
        meta = task_meta(a.id)
        if not meta: print("1 нет задачи"); return 1
        meta["status"] = task_status(a.id)
        print(json.dumps(meta, ensure_ascii=False)); return 0
    if a.sub == "list":
        ts = all_tasks()
        for m in ts: print(json.dumps(m, ensure_ascii=False))
        if not ts: print("задач нет")
        return 0
    return 2

# ---------- index / journal / birth / inbox ----------
def cmd_index(a):
    ip = os.path.join(FIX, "INDEX.tsv")
    if a.sub == "append":
        rc = _guard_write(a, ["fixrealm/INDEX.tsv"], "append")
        if rc: return rc
        row = a.row or ""
        cells = row.rstrip("\n").split("\t")
        if len(cells) != 12: print("1 строка INDEX: ровно 12 колонок"); return 1
        cid, new_truth, nov = cells[0], cells[1], cells[2]
        if nov not in NOVELTY: print("1 новизна не из набора cls knw nfd unc"); return 1
        prev = index_rows().get(cid)
        old = prev[1] if prev else ""
        ok, msg = _truth_gate(cid, old, new_truth, getattr(a, "by", None) or getattr(a, "owner", ""), getattr(a, "counter", None))
        if not ok: print(msg); return 1
        if not _append_shared(ip, row.rstrip("\n")):
            print("1 обратное чтение не подтвердило (3 попытки)"); return 1
        _regen_index_md()
        print("200 строка INDEX добавлена"); return 0
    if a.sub == "md":
        rows = index_rows()
        lines = ["# INDEX — человеческий вид указателя утверждений", "",
                 "Генерируется из INDEX.tsv инструментом qwr.py index md. Руками не править.",
                 "Номер и карточка — гиперссылки: прочёл, тыкнул, перелетел.", "",
                 "| id | истина | новизна | опора | формулировка | метод | польза | карточка | данные |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        dep = depend_rows()
        def relfix(p):
            if not p: return ""
            return p[len("fixrealm/"):] if p.startswith("fixrealm/") else p
        for i in sorted(rows):
            c = rows[i]
            get = lambda k: c[k] if len(c) > k else ""
            cardrel = relfix(get(5)); datarel = relfix(get(6))
            idcell = f"[{get(0)}]({cardrel})" if cardrel else get(0)
            cardcell = f"[открыть]({cardrel})" if cardrel else "—"
            datacell = f"[данные]({datarel})" if datarel else "—"
            ground = dep[i]["ground"] if i in dep else "abs"
            if ground == "cnd" and stages_since(dep[i]["at"]) > CEILINGS["assume_deadline"]: ground = "cnd overdue"
            lines.append(f"| {idcell} | {get(1)} | {get(2)} | {ground} | {get(3)} | {get(4)} | {get(8)} | {cardcell} | {datacell} |")
        write(os.path.join(FIX, "INDEX.md"), "\n".join(lines) + "\n")
        print(f"200 INDEX.md строк={len(rows)}"); return 0
    if a.sub == "check":
        rows = index_rows(); drift = []
        for i, c in rows.items():
            cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
            if cp and os.path.isfile(cp):
                txt = read(cp)
                mt = re.search(r"истина:\s*(\w+)", txt); mn = re.search(r"новизна:\s*(\w+)", txt)
                if mt and mt.group(1) != c[1]: drift.append(f"{i} истина {mt.group(1)}!={c[1]}")
                if mn and mn.group(1) != c[2]: drift.append(f"{i} новизна {mn.group(1)}!={c[2]}")
        _, awaiting = _compute_drift_awaiting(rows)
        cache_write(len(drift), awaiting)  # 22.2: cache updated by index check
        if drift: print("ДРЕЙФ: " + "; ".join(drift)); return 1
        print("OK дрейфа нет"); return 0
    return 2

def cmd_journal(a):
    rc = _guard_write(a, ["fixrealm/JOURNAL.md"], "append")
    if rc: return rc
    jp = os.path.join(FIX, "JOURNAL.md")
    line = f"- {now()} | {a.by} | {a.text}\n"
    append(jp, line)
    print("200 строка JOURNAL добавлена"); return 0

def cmd_birth(a):
    if getattr(a, "sub", "record") == "list":
        bd = os.path.join(BOT, "a2a", "births"); out = []
        if os.path.isdir(bd):
            for f in sorted(os.listdir(bd)):
                if not f.endswith(".json"): continue
                try: r = json.loads(read(os.path.join(bd, f)))
                except Exception: continue
                out.append(f"{r.get('born_at','')}\t{r.get('owner','')}\t{r.get('role','')}\t{r.get('task','')}\t{r.get('ver','')}")
        print("\n".join(out) if out else "рождений нет"); return 0
    if not (a.owner and a.role): print("1 birth record: нужны --owner --role"); return 1
    bp = os.path.join(BOT, "a2a", "births", f'{now().replace(":","").replace("-","")}-{a.owner}.json')
    if os.path.isfile(bp): print("1 рождение уже есть, перезапись запрещена"); return 1
    rec = {"owner":a.owner,"role":a.role,"task":a.task or "","born_at":now(),"ver":composite_ver()}
    write(bp, json.dumps(rec, ensure_ascii=False)+"\n"); print("201 рождение"); return 0

def cmd_inbox(a):
    if getattr(a, "sub", "send") == "read":
        p = os.path.join(BOT, "a2a", "inbox.jsonl"); msgs = []
        if os.path.isfile(p):
            for line in read(p).splitlines():
                if not line.strip(): continue
                try: m = json.loads(line)
                except Exception: continue
                if getattr(a, "to", None) and m.get("to") != a.to: continue
                msgs.append(m)
        for m in msgs[-50:]:
            print(f"{m.get('at','')}\t{m.get('from','')}->{m.get('to','')}\t{m.get('kind','')}\t{m.get('text','')}")
        if not msgs: print("inbox пуст")
        return 0
    if not (getattr(a, "frm", None) and a.to and a.kind and a.text):
        print("1 inbox send: нужны --from --to --kind --text"); return 1
    rc = _guard_write(a, ["qwr/bot/a2a/inbox.jsonl"], "append")
    if rc: return rc
    msg = {"from":a.owner,"to":a.to,"kind":a.kind,"text":a.text,"at":now()}
    append(os.path.join(BOT,"a2a","inbox.jsonl"), json.dumps(msg, ensure_ascii=False)+"\n")
    print("200 сообщение"); return 0

# ---------- park ----------
def cmd_park(a):
    pp = os.path.join(BOT, "a2a", "park.tsv")
    if not os.path.isfile(pp): write(pp, "branch\tstatus\treason\tat\n")
    if a.sub == "check":
        tasks = all_tasks()
        branches = {}
        for t in tasks:
            b = t.get("branch", t["id"])
            p = os.path.join(tasks_dir(), t["id"] + ".tsv")
            for line in read(p).splitlines()[1:]:
                c = line.split("\t")
                if len(c) >= 4 and c[2] == "done":
                    branches.setdefault(b, []).append("none" if "shift:none" in c[3] else "shift")
        parked = []
        existing = park_state()
        for b, hist in branches.items():
            tail = hist[-3:]
            if len(tail) == 3 and all(x == "none" for x in tail):
                parked.append(b)
                if existing.get(b, {}).get("status") == "park": continue  # 6.8 idempotent
                append(pp, f"{b}\tpark\tтри этапа без сдвига\t{now()}\n")
        print("PARK: " + (",".join(parked) if parked else "нет")); return 0
    if a.sub == "set":
        append(pp, f"{a.branch}\tpark\t{a.reason or ''}\t{now()}\n"); print("200 park"); return 0
    if a.sub == "unset":
        append(pp, f"{a.branch}\tactive\t{a.reason or 'разморозка'}\t{now()}\n"); print("200 разморожена"); return 0
    return 2

# ---------- report ----------
def cmd_report(a):
    if not a.state or a.state not in ("ЗЕЛЕНО", "КРАСНО"):
        print("1 СОСТОЯНИЕ обязательно: ЗЕЛЕНО|КРАСНО"); return 1
    if not a.verdict or a.verdict not in ("ПУБЛИКОВАТЬ", "НЕ ПУБЛИКОВАТЬ"):
        print("1 ВЕРДИКТ обязателен: ПУБЛИКОВАТЬ|НЕ ПУБЛИКОВАТЬ"); return 1
    reason = a.reason or "этап завершён"
    if len(reason.split()) > 10: print("1 причина вердикта больше 10 слов"); return 1
    if a.exact and not getattr(a, "source", None): print("1 точный расход требует источника (--source)"); return 1
    read_t = 0
    for p in (a.read or []):
        fp = p if os.path.isabs(p) else os.path.join(ROOT, p)
        if os.path.isfile(fp): read_t += est_file(fp)
    expense = f"расход токенов: {a.exact} (источник: {a.source})" if a.exact else f"расход токенов: {read_t} (оценка)"
    lines = [f"РОЛЬ: {a.role} | владелец: {a.owner}",
             f"ЗАДАЧА: {a.task or '—'}",
             f"РЕЗУЛЬТАТ: {a.result or '—'}",
             f"НОВЫЕ НОМЕРА: {a.numbers or '—'}",
             f"СДВИГ: {a.shift or 'нет'}",
             expense]
    try:
        sl = slice_dict()
        lines.append(f"ДОЛГ LIT: active={sl['debt_lit_active']} latent={sl['debt_lit_latent']} всего={sl['debt_lit']}")
    except Exception:
        lines.append("ДОЛГ LIT: нет данных")
    raised = []
    meta = task_meta(a.task) if a.task else None
    branch = (meta or {}).get("branch", a.task or "")
    for n, p in _ceil_files():
        kv = _ceil_kv(p)
        if kv.get("задача") == (a.task or "") or (branch and kv.get("ветка") == branch):
            raised.append(f"CEIL-{n} {kv.get('было','?')}->{kv.get('стало','?')}")
    lines.append("АВТОПОТОЛОК: " + ("; ".join(raised) if raised else "не поднимался"))
    for n, p in _cost_files():
        kv = _ceil_kv(p)
        if kv.get("задача") == (a.task or ""):
            lines.append(f"ФАКТ РАСХОДА: ops={kv.get('ops_fact','—')} расхождение={kv.get('divergence','—')} COST-{n}")
            break
    lines.append(f"ВЕРСИЯ: {composite_ver()}")
    if a.note: lines.append(a.note)
    lines.append(f"СОСТОЯНИЕ: {a.state}")
    lines.append(f"ВЕРДИКТ: {a.verdict} — {reason}")
    if len(lines) > 30: print("1 отчёт больше 30 строк"); return 1
    append(os.path.join(BOT, "a2a", "last.tsv"), f"{a.role}\t{now()}\n")
    write(os.path.join(BOT, "a2a", "last_report.json"), json.dumps(
        {"role": a.role, "owner": a.owner, "task": a.task or "", "state": a.state,
         "verdict": a.verdict, "reason": reason, "at": now()}, ensure_ascii=False))
    _renew_lease(a.owner, a.task)
    print("\n".join(lines)); return 0

# ---------- lever ----------
def cmd_lever(a):
    line = a.line.strip()
    source = getattr(a, "source", "owner") or "owner"
    if line.startswith("АВТОПОТОЛОК"):
        print("1 АВТОПОТОЛОК — не рычаг: автоподнятие идёт через ceiling auto"); return 1
    if not line.startswith("РЫЧАГ"): print("1 нет слова РЫЧАГ, это не приказ"); return 1
    body = line.split(":", 1)[1].strip() if ":" in line else line[len("РЫЧАГ"):].strip()
    parts = body.split(); cmd = parts[0].upper() if parts else ""
    HUMAN_ONLY = {"ПРОТОКОЛ", "ОБНОВЛЕНИЕ", "РАСЧИСТИ"}
    if source == "auto" and cmd in HUMAN_ONLY:
        print("1 подделка рычага владельцем агентом запрещена (HUMAN-ONLY)"); return 1
    if cmd in ("ОТЧЁТ", "ОТЧЕТ", "СТАТУС", "ОБЗОР"):
        return cmd_slice(a)
    if cmd == "РАСЧИСТИ":
        api = getattr(a, "api", None) or "local"
        locks, _ = locks_any(api)
        n = 0
        for m in locks:
            if not lock_live(m):
                append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                    {"from": "system", "to": m.get("owner", ""), "kind": "stale_release",
                     "text": "замок снят рычагом РАСЧИСТИ", "at": now()}, ensure_ascii=False) + "\n")
                if api == "github":
                    rel = "qwr/bot/a2a/locks/" + m["_file"]
                    st, old, sha = gh_get_file(rel)
                    if st == 200: gh("DELETE", rel, {"message": "РЫЧАГ РАСЧИСТИ", "sha": sha})
                lp = os.path.join(locks_dir(), m["_file"])
                if os.path.isfile(lp): os.remove(lp)
                n += 1
        print(f"200 снято брошенных замков: {n}"); return 0
    if cmd == "ПОТОЛОК":
        by = getattr(a, "by", None) or "owner"
        if len(parts) == 1:
            print(json.dumps({"hard": LIMITS, "soft": [dict(v) for v in ceiling_rows().values()]}, ensure_ascii=False)); return 0
        subcmd = parts[1].upper()
        if subcmd == "ОПЕРАЦИИ" and len(parts) >= 3:
            return cmd_ceiling(argparse.Namespace(owner_lever=True, sub="set", key="ops", value=parts[2],
                scope=getattr(a, "scope", None) or "global", reason=" ".join(parts[3:]) or "рычаг владельца",
                expected="", by=by, source=source))
        if subcmd == "ТОКЕНЫ" and len(parts) >= 3:
            if parts[2] not in ("x1", "x2", "x4", "max"): print("1 ступени ПОТОЛОК ТОКЕНЫ: x2|max"); return 1
            reason = " ".join(parts[3:])
            if not reason: print("1 причина и ожидаемый выигрыш обязательны"); return 1
            return cmd_ceiling(argparse.Namespace(owner_lever=True, sub="set", key="tokens", value=parts[2],
                scope=getattr(a, "scope", None) or "global", reason=reason, expected="", by=by, source=source))
        try:
            float(parts[1])
            return cmd_ceiling(argparse.Namespace(owner_lever=True, sub="set", key="ops", value=parts[1], scope="global",
                reason=" ".join(parts[2:]) or "рычаг владельца (устаревшее имя ПОТОЛОК)", expected="", by=by, source=source))
        except ValueError:
            print("1 ПОТОЛОК ОПЕРАЦИИ <N> или ПОТОЛОК ТОКЕНЫ <x2|max>"); return 1
    if cmd == "АВТОПОТОЛОК":
        if len(parts) >= 2 and parts[1].upper() in ("ВЫКЛ", "ВКЛ"):
            return cmd_ceiling(argparse.Namespace(owner_lever=True, sub="set", key="auto",
                value="off" if parts[1].upper() == "ВЫКЛ" else "on", scope="global",
                reason="рычаг владельца", expected="", by=getattr(a, "by", None) or "owner", source="owner"))
        print("1 РЫЧАГ: АВТОПОТОЛОК ВЫКЛ|ВКЛ"); return 1
    if cmd == "ОБНОВЛЕНИЕ":
        write(os.path.join(BOT, "a2a", "mandate.json"), json.dumps(
            {"kind": "update", "at": now(), "by": getattr(a, "by", None) or "owner"}, ensure_ascii=False))
        print("200 ОБНОВЛЕНИЕ принято: выполняй resume, upgrade пересоберёт манифест"); return 0
    if cmd == "РАЗМОРОЗЬ":
        if len(parts) < 2: print("1 укажите ветку"); return 1
        a.sub = "unset"; a.branch = parts[1]; a.reason = " ".join(parts[2:]) or "рычаг владельца"
        return cmd_park(a)
    if cmd == "СЛОВАРЬ":
        tp = os.path.join(FIX, "TERMS.md")
        print(read(tp) if os.path.isfile(tp) else "TERMS.md нет"); return 0
    if cmd == "ПРОТОКОЛ":
        write(os.path.join(BOT, "a2a", "mandate.json"), json.dumps(
            {"kind": "protocol", "at": now(), "by": getattr(a, "by", None) or "owner"}, ensure_ascii=False))
        print("HUMAN-ONLY: правка протокола ролью EDT по рычагу; захватите EDT, правьте, пересоберите манифест"); return 0
    if cmd == "ПУБЛИКУЙ":
        a.state = None; a.verdict = None; a.repo = None; a.message = None
        return cmd_publish(a)
    print(f"1 неизвестный рычаг {cmd}"); return 1

# ---------- v1.1 state helpers ----------
FENCE = chr(96) * 3  # markdown code fence built at runtime: no literal triple-backtick in source (monolith round-trip)
def depend_rows():
    """DEPEND.tsv last-wins per id. Absence of row = abs (block 2.2)."""
    p = os.path.join(FIX, "DEPEND.tsv"); rows = {}
    if os.path.isfile(p):
        for line in read(p).splitlines()[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            if len(c) >= 5: rows[c[0]] = {"id": c[0], "base": [b for b in c[1].split(",") if b], "ground": c[2], "at": c[3], "by": c[4]}
    return rows

def branch_rows():
    p = os.path.join(FIX, "BRANCH.tsv"); rows = {}
    if os.path.isfile(p):
        for line in read(p).splitlines()[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            if len(c) >= 9:
                rows[c[0]] = {"point": c[0], "card": c[1], "question": c[2], "parent": c[3],
                              "depth": int(c[4] or 1), "tried": int(c[5] or 0), "status": c[6],
                              "angles": c[7], "at": c[8]}
    return rows

def ceiling_rows():
    p = os.path.join(BOT, "a2a", "ceiling.tsv"); rows = {}
    if os.path.isfile(p):
        for line in read(p).splitlines()[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            if len(c) >= 8:
                rows[(c[1], c[3])] = {"at": c[0], "key": c[1], "value": c[2], "scope": c[3],
                                      "reason": c[4], "expected": c[5], "by": c[6], "source": c[7]}
    return rows

def ceiling_get(key, scope="global"):
    rows = ceiling_rows()
    if (key, scope) in rows: return rows[(key, scope)]["value"]
    if scope != "global" and (key, "global") in rows: return rows[(key, "global")]["value"]
    return None

def cache_read():
    p = os.path.join(BOT, "a2a", "cache.json")
    if os.path.isfile(p):
        try: return json.loads(read(p))
        except Exception: pass
    return None

def cache_write(drift, awaiting):
    write(os.path.join(BOT, "a2a", "cache.json"),
          json.dumps({"drift": drift, "awaiting_chk": awaiting, "at": now(),
                      "index_sig": _index_sig()}, ensure_ascii=False))

def _index_sig():
    p = os.path.join(FIX, "INDEX.tsv")
    sig = ""
    if os.path.isfile(p):
        st = os.stat(p); sig = f"{st.st_size}:{st.st_mtime_ns}"
    cd = os.path.join(FIX, "cards"); csig = []
    if os.path.isdir(cd):
        for f in sorted(os.listdir(cd)):
            if f.endswith(".md"):
                st = os.stat(os.path.join(cd, f)); csig.append(f"{f}:{st.st_size}:{st.st_mtime_ns}")
    return sig + "|" + ",".join(csig)

def card_field(txt, name):
    m = re.search(rf"^{name}:\s*(.*)$", txt, re.M | re.I)
    return m.group(1).strip() if m else ""

def card_ground(cid, dep=None):
    dep = dep if dep is not None else depend_rows()
    return dep[cid]["ground"] if cid in dep else "abs"

def cnd_depth(cid, dep=None, seen=None):
    dep = dep if dep is not None else depend_rows()
    seen = seen or set()
    if cid in seen or cid not in dep: return 0
    seen.add(cid)
    if dep[cid]["ground"] != "cnd": return 0
    return 1 + max([cnd_depth(b, dep, seen) for b in dep[cid]["base"]] or [0])

def stages_since(ts):
    """Count JOURNAL stage lines after ts (2.7 deadline = 5 stages)."""
    jp = os.path.join(FIX, "JOURNAL.md"); n = 0
    if os.path.isfile(jp):
        for line in read(jp).splitlines():
            m = re.match(r"- (\S+) \|", line)
            if m and m.group(1) > ts: n += 1
    return n

def no_shift_series(branch):
    """Trailing done-stages without shift on the branch (13.5, 17.7)."""
    hist = []
    td = tasks_dir()
    if os.path.isdir(td):
        for f in sorted(os.listdir(td)):
            if not f.endswith(".tsv"): continue
            meta = task_meta(f[:-4]) or {}
            if meta.get("branch", f[:-4]) != branch: continue
            for line in read(os.path.join(td, f)).splitlines()[1:]:
                c = line.split("\t")
                if len(c) >= 4 and c[2] == "done":
                    hist.append("none" if "shift:none" in c[3] else "shift")
    n = 0
    for x in reversed(hist):
        if x == "none": n += 1
        else: break
    return n

def next_data_num(prefix):
    d = os.path.join(FIX, "data"); n = 0
    if os.path.isdir(d):
        for f in os.listdir(d):
            m = re.match(rf"{prefix}-(\d+)", f)
            if m: n = max(n, int(m.group(1)))
    return n + 1

def subject_budget(branch=None):
    mult = ceiling_get("tokens", f"branch:{branch}") if branch else None
    mult = mult or ceiling_get("tokens") or "x1"
    base = CEILINGS["subject_default"]
    cap = LIMITS["input"]
    if mult == "max": return min(CEILINGS["window_tokens"] - CEILINGS["reserve_tokens"], cap)
    try: return min(int(base * float(str(mult).lstrip("x"))), cap)
    except Exception: return min(base, cap)

def task_closure(tid):
    """Cards of the task block + transitive links (17.4)."""
    meta = task_meta(tid) or {}
    nums = block_numbers(meta.get("block", ""))
    rows = index_rows()
    ids = {i for i in rows if re.match(r"A(\d+)$", i) and int(i[1:]) in nums}
    frontier = list(ids); seen = set(ids)
    while frontier:
        cur = frontier.pop()
        links = rows[cur][7] if len(rows[cur]) > 7 else ""
        for b in re.split(r"[,;\s]+", links):
            b = b.strip()
            if b in rows and b not in seen:
                seen.add(b); frontier.append(b)
    files = []
    for i in sorted(seen):
        c = rows[i]
        for k in (5, 6):
            if len(c) > k and c[k]:
                fp = os.path.join(ROOT, c[k])
                if os.path.isfile(fp): files.append((c[k], est_file(fp)))
    return files

def slice_dict(api=None):
    """Internal slice builder shared by cmd_slice and resume/fork."""
    api = api or os.environ.get("QWR_API", "local")
    locks, lock_src = locks_any(api)
    live = [m for m in locks if lock_live(m)]
    roles = {}
    for m in live: roles[m.get("role", "?")] = m.get("owner", "?")
    tasks = all_tasks()
    idx = index_rows()
    dep = depend_rows()
    # 6.2: debt_chk = open check tasks + cards explicitly marked awaiting CHK, NOT every emp.
    cache = cache_read()
    if cache is None or cache.get("index_sig") != _index_sig():
        drift, awaiting = _compute_drift_awaiting(idx)
        cache_write(drift, awaiting)
        cache = cache_read()
    debt_chk = sum(1 for t in tasks if t.get("status") in ("check", "verify")) + int(cache.get("awaiting_chk", 0))
    khi = sum(1 for c in idx.values() if c[1] == "hyp")
    # 20.2 triage: def and reserved block A9001-A9099 excluded from debt.
    lit_active = lit_latent = lit_other = 0
    for i, c in idx.items():
        if c[2] != "unc" or c[1] == "def": continue
        m = re.match(r"A(\d+)$", i)
        if m and RESERVED_BLOCK[0] <= int(m.group(1)) <= RESERVED_BLOCK[1]: continue
        util = c[8] if len(c) > 8 else ""
        if util == "latent": lit_latent += 1
        elif c[1] in ("prf", "emp"): lit_active += 1
        else: lit_other += 1
    debt_lit = lit_active + lit_latent + lit_other
    park = {b: v["reason"] for b, v in park_state().items() if v["status"] == "park"}
    ready = [t["id"] for t in tasks if t.get("status") == "ready" and t.get("branch", t["id"]) not in park]
    # open questions = opn cards + open/blk tasks; ready tasks belong to WRK, not EUR.
    open_q = sum(1 for t in tasks if t.get("status") in ("open", "blk"))
    open_q += sum(1 for c in idx.values() if c[1] == "opn")
    cards_n = len(idx)
    # 2.8 assumption metrics
    open_ass = [d for i, d in dep.items() if d["ground"] == "cnd" and idx.get(i, ["", "opn"])[1] not in ("ref", "ann")]
    overdue = [d["id"] for d in open_ass if stages_since(d["at"]) > CEILINGS["assume_deadline"]]
    cnd_n = sum(1 for i in idx if card_ground(i, dep) == "cnd")
    depth_max = max([cnd_depth(i, dep) for i in idx] or [0])
    # 4.x branch metrics
    br = branch_rows()
    branch_open = sum(1 for v in br.values() if v["status"] == "open")
    return_due = 0
    for pnt, v in br.items():
        if v["status"] != "open": continue
        kids = [w for w in br.values() if w["parent"] == pnt]
        if kids and all(w["status"] in ("done", "park", "ref", "ann") for w in kids):
            return_due += 1
    # 15.10 intake draft rows
    intake_rows = 0
    dd = os.path.join(FIX, "data")
    if os.path.isdir(dd):
        for f in os.listdir(dd):
            if f.startswith("INTAKE-") and f.endswith(".tsv"):
                intake_rows += max(0, len(read(os.path.join(dd, f)).splitlines()) - 1)
    last_role = ""
    lp = os.path.join(BOT, "a2a", "last.tsv")
    if os.path.isfile(lp):
        t = tail_lines(lp, 1)
        if t: last_role = t[0].split("\t")[0]
    fresh_syn = False
    if os.path.isdir(dd):
        s_files = [os.path.join(dd, f) for f in os.listdir(dd) if re.match(r"S\d+\.md$", f)]
        card_times = []
        cd = os.path.join(FIX, "cards")
        if os.path.isdir(cd):
            card_times = [os.path.getmtime(os.path.join(cd, f)) for f in os.listdir(cd) if f.endswith(".md")]
        if s_files and card_times and max(os.path.getmtime(f) for f in s_files) > max(card_times):
            fresh_syn = True
    idle = (len(ready) == 0 and open_q == 0 and debt_chk == 0 and len(live) == 0
            and lit_active == 0 and return_due == 0)
    return {"ver": composite_ver(), "at": now(), "agents": len(live), "roles": roles,
            "lock_src": lock_src, "debt_chk": debt_chk, "khi": khi,
            "debt_lit": debt_lit, "debt_lit_active": lit_active, "debt_lit_latent": lit_latent,
            "nov_unc": debt_lit, "open_q": open_q, "ready": ready, "ready_n": len(ready),
            "park": park, "cards_n": cards_n, "drift": int(cache.get("drift", 0)),
            "assume_open": len(open_ass), "assume_overdue": len(overdue),
            "cnd_depth": depth_max, "cnd_share": round(cnd_n / cards_n, 2) if cards_n else 0.0,
            "branch_open": branch_open, "return_due": return_due, "intake_rows": intake_rows,
            "last_role": last_role, "fresh_syn": fresh_syn, "idle": idle}

def _compute_drift_awaiting(idx):
    drift = awaiting = 0
    for i, c in idx.items():
        cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
        if cp and os.path.isfile(cp):
            txt = read(cp)
            mt = re.search(r"истина:\s*(\w+)", txt, re.I); mn = re.search(r"новизна:\s*(\w+)", txt, re.I)
            if (mt and mt.group(1) != c[1]) or (mn and mn.group(1) != c[2]): drift += 1
            if re.search(r"ожидает:?\s*CHK", txt, re.I): awaiting += 1
    return drift, awaiting

def fork_role(sl):
    """Canonical fork — single source (3.2, 4.3, 20.3, 24.2). Mirrored by DSL state.FORK."""
    busy = set(sl.get("roles", {}))
    ready = sl.get("ready", [])
    if sl.get("agents", 0) >= CEILINGS["agents_max"]:
        return "ОТЧЁТ", "лимит агентов — отчёт и выход", "agents_max"
    def free(r): return r not in busy
    tasks = all_tasks()
    chk_task = next((t["id"] for t in tasks if t.get("status") in ("check", "verify")), "долг проверки")
    if sl["debt_chk"] > 0 and free("CHK"):
        return "CHK", chk_task, "debt_chk>0"
    # 20.3 anti-starvation: LIT yields one cycle when work is ready and LIT just ran.
    if sl["debt_lit_active"] > 0 and free("LIT") and not (sl.get("last_role") == "LIT" and sl["ready_n"] > 0):
        return "LIT", "пакет unc", "debt_lit_active>0"
    if ((sl["ready_n"] == 0 and sl["open_q"] > 0) or sl["return_due"] > 0) and free("PLN"):
        return "PLN", ("возврат ветвления" if sl["return_due"] > 0 else "план"), "голод задач или return_due"
    if sl["drift"] > 0 and free("AUD"):
        return "AUD", "аудит дрейфа", "drift>0"
    if (sl["return_due"] > 0 or (sl["khi"] < CEILINGS["khi_max"] and sl["open_q"] > 0)) and free("EUR"):
        return "EUR", ("возврат ветвления" if sl["return_due"] > 0 else "гипотезы"), "return_due или khi<12"
    if sl["ready_n"] > 0 and free("WRK"):
        return "WRK", (ready[0] if ready else "задача"), "ready"
    if sl["cards_n"] >= CEILINGS["syn_cards"] and not sl.get("fresh_syn") and free("SYN"):
        return "SYN", "обзор", "cards_n>=8"
    if sl["idle"] and free("IDE"):
        return "IDE", "посев направлений", "idle"
    return "ОТЧЁТ", "нет работы — отчёт и выход", "exit"

def guard_check(role, owner, paths, intent="write", task=None, content_file=None, api=None):
    """Core guard (6.1 templates, 15.5 source deny, 21.3 EDT mandate). 0 ok, 1/2 denied."""
    c = card_text(role)
    if c is None: return 2, "2 нет карточки роли"
    def subst(pats):
        out = []
        for p in pats:
            p = p.strip()
            if not p: continue
            if "{task}" in p:
                if not task: continue
                p = p.replace("{task}", task)
            if "{owner}" in p: p = p.replace("{owner}", owner)
            out.append(p)
        return out
    write_p = subst(parse_card_field(c, "write").split(","))
    create_p = subst(parse_card_field(c, "create_only").split(","))
    deny_p = subst(parse_card_field(c, "deny").split(","))
    # 15.5: intake sources are read-only for every role, claim or not.
    sp = os.path.join(BOT, "a2a", "sources.tsv")
    sources = []
    if os.path.isfile(sp):
        for line in read(sp).splitlines()[1:]:
            if line.strip(): sources.append(line.split("\t")[0])
    for p2 in paths:
        if p2 in sources or any(fnmatch.fnmatch(p2, src) for src in sources):
            return 1, f"1 источник intake только чтение {p2}"
    _locks, _ = locks_any(api or "local")
    held_lock = next((m for m in _locks if m.get("role") == role and m.get("owner") == owner), None)
    held = held_lock is not None
    lock_task = (held_lock or {}).get("task") or ""
    if task and lock_task and task != lock_task:
        return 1, f"1 задача из замка {lock_task}, не из CLI {task}"
    task = lock_task or task
    if role == "EDT":
        mand = {}
        mp = os.path.join(BOT, "a2a", "mandate.json")
        if os.path.isfile(mp):
            try: mand = json.loads(read(mp))
            except Exception: mand = {}
        if not held and not mand: return 1, "1 EDT без рычага"
        if mand.get("kind") == "update":
            # 1.4 narrow mandate: MANIFEST + skeleton only; protocol content and results denied.
            skeleton = {"fixrealm/INDEX.tsv","fixrealm/TERMS.md","fixrealm/JOURNAL.md",
                        "fixrealm/DEPEND.tsv","fixrealm/BRANCH.tsv","fixrealm/cards/.gitkeep","fixrealm/data/.gitkeep"}
            for p in paths:
                if p == "MANIFEST.json" and intent in ("write", "create"): continue
                if p in skeleton and intent == "create": continue
                return 1, f"1 рычаг ОБНОВЛЕНИЕ: узкий мандат, запрещено {p}"
            return 0, "0 можно"
    elif not held:
        return 1, "1 нет захвата роли"
    for p in paths:
        if match_globs(p, deny_p): return 1, f"1 deny {p}"
        if intent == "create":
            if not (match_globs(p, create_p) or match_globs(p, write_p)): return 1, f"1 не create_only {p}"
        else:
            if not match_globs(p, write_p): return 1, f"1 не write {p}"
        m = re.search(r"cards/A(\d+)\.md$", p)
        if m:
            if not task: return 1, f"1 карточка без задачи в замке {p}"
            meta = task_meta(task) or {}
            if int(m.group(1)) not in block_numbers(meta.get("block", "")):
                return 1, f"1 номер вне блока {p}"
    if content_file and os.path.isfile(content_file):
        if re.search(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})", read(content_file)):
            return 1, "1 секрет в содержимом"
    return 0, "0 можно"

import fnmatch

# ---------- block 1: resume / upgrade / unpack ----------
def cmd_resume(a):
    """1.2: the ONLY first command after reading GATE. Never asks the human (1.5)."""
    import contextlib, io as _io
    cmd_init(argparse.Namespace(quiet=True))
    buf = _io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cmd_manifest(argparse.Namespace(check=True, build=None))
    print(buf.getvalue().strip())
    if rc == 1:
        print("ДАЛЬШЕ: ОТЧЁТ blk протокол повреждён (CORRUPT) — записей не делать, выход")
        return 1
    old_ver = composite_ver()
    if rc == 3:
        if cmd_upgrade(argparse.Namespace(by=getattr(a, "by", None) or "resume")) != 0:
            print("ДАЛЬШЕ: ОТЧЁТ blk upgrade не удался — выход")
            return 1
    # schema migrations: additive only, nothing deleted (1.2). init ensures new registries.
    cmd_init(argparse.Namespace(quiet=True))
    buf2 = _io.StringIO()
    with contextlib.redirect_stdout(buf2):
        rc_d = cmd_doctor(argparse.Namespace(measure=False))
    if rc_d != 0:
        fails = [l for l in buf2.getvalue().splitlines() if l.startswith("FAIL")]
        print("\n".join(fails[:10]))
        print("ДАЛЬШЕ: ОТЧЁТ blk doctor FAIL — чини поставку, работу не выдумывать")
        return 1
    print("DOCTOR OK")
    if composite_ver() != old_ver and not os.environ.get("QWR_NO_SELFTEST"):
        if cmd_selftest(argparse.Namespace()) != 0:
            print("ДАЛЬШЕ: ОТЧЁТ blk selftest FAIL при смене версии — не публиковать")
            return 1
    sl = slice_dict(getattr(a, "api", None))
    role, hint, reason = fork_role(sl)
    print(f"ДАЛЬШЕ: {role} {hint}")
    return 0

def cmd_upgrade(a):
    """1.3: rebuild manifest, raise build, JOURNAL, budgets, normalize uploaded files."""
    moved, quar = [], []
    qdir = os.path.join(ROOT, "qwr", "quarantine")
    def quarantine(p, why):
        os.makedirs(qdir, exist_ok=True)
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        target = os.path.join(qdir, rel.replace("/", "__")); k = 1
        while os.path.exists(target):
            target = os.path.join(qdir, rel.replace("/", "__") + f".{k}"); k += 1
        shutil.move(p, target); quar.append(f"{rel} ({why})")
    def move_to(p, rel_target, why):
        t = os.path.join(ROOT, rel_target)
        if os.path.exists(t): quarantine(p, why + ", канонический путь занят")
        else:
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.move(p, t); moved.append(f"{rel_target} <- {os.path.relpath(p, ROOT)} ({why})")
    anomalies = []
    if os.path.isfile(os.path.join(ROOT, "GATE.txt")):
        anomalies.append((os.path.join(ROOT, "GATE.txt"), "qwr/bot/GATE.txt", "GATE в корне"))
    rootbot = os.path.join(ROOT, "bot")
    if os.path.isdir(rootbot):
        for base, _, fs in os.walk(rootbot):
            for f in fs:
                p = os.path.join(base, f)
                rel = "qwr/bot/" + os.path.relpath(p, rootbot).replace(os.sep, "/")
                anomalies.append((p, rel, "bot/ вместо qwr/bot/"))
    for base, dirs, fs in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "fixrealm", "quarantine", "__pycache__")]
        for f in fs:
            p = os.path.join(base, f)
            if re.search(r"( 2| ?\(1\))(?=\.[A-Za-z]+$|$)", f):
                canon = re.sub(r"( 2| ?\(1\))(?=\.[A-Za-z]+$|$)", "", f)
                anomalies.append((p, os.path.relpath(os.path.join(base, canon), ROOT).replace(os.sep, "/"), "суффикс дубля загрузки"))
            elif ("MONOLITH" in f.upper() or "MONVOL" in f.upper()) and f.endswith(".md"):
                anomalies.append((p, None, "монолит/часть только для анализа"))
    botdir = os.path.join(ROOT, "qwr", "bot")
    if os.path.isdir(botdir):
        for base, dirs, fs in os.walk(botdir):
            dirs[:] = [d for d in dirs if d not in ("a2a", "__pycache__")]
            for f in fs:
                if f.startswith("."): continue
                p = os.path.join(base, f)
                rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
                if rel not in EXPECTED_FILES:
                    anomalies.append((p, None, "осиротевший файл вне состава новой поставки"))
    for p, rel, why in anomalies:
        if not os.path.exists(p): continue
        if rel is None: quarantine(p, why)
        else: move_to(p, rel, why)
    gi = os.path.join(ROOT, ".gitignore")
    lines = read(gi).splitlines() if os.path.isfile(gi) else []
    for pat in ANALYSIS_PATTERNS + ["qwr/quarantine/", "__pycache__/"]:
        if pat not in lines: lines.append(pat)
    write(gi, "\n".join(lines) + "\n")
    write(os.path.join(BOT, "a2a", "mandate.json"),
          json.dumps({"kind": "update", "at": now(), "by": getattr(a, "by", "owner")}, ensure_ascii=False))
    if cmd_manifest(argparse.Namespace(check=False, build=None)) != 0:
        print("UPGRADE FAIL: манифест не пересобран"); return 1
    gate_ok = est_file(os.path.join(BOT, "GATE.txt")) <= LIMITS["gate"]
    needs_ok = True
    for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]:
        c = card_text(r)
        if not c: continue
        ns = [n.strip() for n in parse_card_field(c, "needs").split(",") if n.strip()]
        tot = sum(est_file(os.path.join(BOT, "mod", n + ".txt")) for n in ns if os.path.isfile(os.path.join(BOT, "mod", n + ".txt")))
        needs_ok = needs_ok and tot <= LIMITS["needs"]
    append(os.path.join(FIX, "JOURNAL.md"),
           f"- {now()} | upgrade | ОБНОВЛЕНИЕ: манифест пересобран, переложено {len(moved)}, карантин {len(quar)}\n")
    print(f"UPGRADE OK moved={len(moved)} quarantined={len(quar)} budgets={'OK' if gate_ok and needs_ok else 'FAIL'}")
    for m in moved: print("  переложено: " + m)
    for q in quar: print("  карантин: " + q)
    return 0 if gate_ok and needs_ok else 1

def cmd_unpack(a):
    """1.3: monolith-only upload -> modular delivery by 'Файл `path`' markers."""
    txt = read(a.file) if os.path.isabs(a.file) else read(os.path.join(ROOT, a.file))
    pat = re.compile("Файл `([^`]+)`\s*\n+" + FENCE + "(\w*)\n(.*?)" + FENCE, re.S)
    n = 0
    for m in pat.finditer(txt):
        rel, body = m.group(1), m.group(3)
        if rel == "MANIFEST.json" or rel.startswith("fixrealm/"): continue
        if ".." in rel or rel.startswith("/"):
            print("UNPACK ОТКАЗ: путь " + rel); return 1
        if rel not in EXPECTED_FILES:
            print("UNPACK ОТКАЗ: путь вне состава поставки " + rel); return 1
        write(os.path.join(ROOT, rel), body.rstrip("\n") + "\n"); n += 1
    if n == 0:
        print("UNPACK ОТКАЗ: маркеры «Файл `путь`» не найдены"); return 1
    cmd_init(argparse.Namespace(quiet=True))
    rc = cmd_manifest(argparse.Namespace(check=False, build=None))
    print(f"UNPACK OK files={n}")
    return rc

# ---------- block 24.5: heritage migration (additive, never deletes) ----------
def cmd_migrate(a):
    d = load_dicts()
    fixed, manual = [], []
    cd = os.path.join(FIX, "cards")
    bodies = {}
    if os.path.isdir(cd):
        for f in sorted(os.listdir(cd)):
            if not f.endswith(".md"): continue
            cid = f[:-3]; p = os.path.join(cd, f)
            txt = orig = read(p)
            txt = re.sub(r"%s\d+", lambda m: d.get(m.group(0), m.group(0)), txt)
            unknown = sorted(set(c for c in re.findall(r"%[cgrs]\d+", txt) if c not in d))
            if unknown: manual.append(f"{cid}: неизвестные коды {','.join(unknown)} — расшифровать вручную")
            if not re.search(r"^опора:", txt, re.M | re.I):
                txt += "\nопора: abs\n"
            if "допущения" not in txt.lower():
                txt += "\n## Допущения\n\nнет (наследие b25; условные основания не зарегистрированы)\n"
            if not re.search(r"^провенанс:", txt, re.M | re.I):
                txt += "\nпровенанс: наследие b25, источник не указан — задача уточнения PLN\n"
            h = hashlib.sha256(txt.encode()).hexdigest()
            if h in bodies: manual.append(f"{cid}: дубль тела {bodies[h]} — снять ревизией WRK")
            bodies[h] = cid
            if txt != orig:
                write(p, txt); fixed.append(cid)
    for i, c in index_rows().items():
        if len(c) > 5 and ";" in c[5]:
            manual.append(f"{i}: склеенный путь {c[5]} — разобрать ревизией WRK")
    if manual:
        append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
            {"from": "system", "to": "PLN", "kind": "task_request",
             "text": "миграция наследия: ручные дефекты " + "; ".join(manual[:8]), "at": now()}, ensure_ascii=False) + "\n")
    append(os.path.join(FIX, "JOURNAL.md"),
           f"- {now()} | migrate | миграция наследия: нормализовано {len(fixed)}, ручных дефектов {len(manual)}\n")
    print(f"MIGRATE: fixed={len(fixed)} manual={len(manual)}")
    for m in manual: print("  вручную: " + m)
    return 0

# ---------- block 12.3: decompile (generated Russian human view) ----------
GLOSS = {
    "debt_chk": "долг проверки", "debt_lit_active": "активный долг новизны",
    "debt_lit_latent": "отложенный долг новизны", "debt_lit": "долг новизны",
    "return_due": "возвраты ветвления к обработке", "branch_open": "открытые точки ветвления",
    "ready_n": "число готовых задач", "open_q": "открытые вопросы", "cards_n": "число карточек",
    "khi": "очередь гипотез", "drift": "дрейф осей", "idle": "простой роя",
    "assume_open": "открытые допущения", "assume_overdue": "просроченные допущения",
    "cnd_depth": "глубина условной цепочки", "cnd_share": "доля условных карточек",
    "intake_rows": "строки черновика импорта", "last_role": "последняя роль",
    "fresh_syn": "свежий обзор", "agents": "живые агенты", "roles": "занятые роли",
    "slice": "срез состояния", "manifest": "манифест", "resume": "возобновление",
    "upgrade": "обновление поставки", "unpack": "разбор монолита", "vol": "части монолита", "init": "создание каркаса",
    "doctor": "проверка поставки", "selftest": "самотест", "guard": "проверка прав",
    "precheck": "самопроверка на данных", "lint": "проверка целостности", "publish": "публикация",
    "merge": "слияние в main", "push": "пуш", "claim": "захват роли", "release": "освобождение",
    "lock": "замок", "stale": "брошенный", "epoch": "эпоха", "trace": "след",
    "card": "карточка", "cards": "карточки", "data": "данные", "proof": "доказательство",
    "cnd": "условно", "abs": "безусловно", "ann": "аннулировано", "ref": "опровергнуто",
    "prf": "доказано", "emp": "эмпирически", "hyp": "гипотеза", "opn": "открыто",
    "def": "определение", "unc": "не проверялось", "nfd": "не найдено", "knw": "известно",
    "cls": "классика", "latent": "отложенная польза", "active": "активная польза",
    "shift": "сдвиг", "park": "заморозка ветки", "blk": "непонятное в след",
    "owner": "владелец", "task": "задача", "block": "блок номеров", "budget": "бюджет",
    "ceiling": "потолок", "deficit": "дефицит", "trigger": "триггер", "stage": "этап",
    "session": "сессия", "branch": "ветка", "point": "точка ветвления", "angle": "угол атаки",
    "operator": "оператор", "etalon": "эталон", "seed": "посев", "subject": "предмет",
    "novelty": "новизна", "truth": "истина", "ground": "опора", "base": "основание",
    "cascade": "каскад", "dependents": "зависимые карточки", "provenance": "провенанс",
    "intake": "импорт", "source": "источник", "dup_of": "дубликат", "kind": "вид",
    "HUMAN-ONLY": "только человеком через рычаг", "UPDATE": "ОБНОВЛЕНИЕ", "CORRUPT": "ПОВРЕЖДЕНИЕ",
    "AND": "и", "OR": "или", "NOT": "не", "free": "свободен", "busy": "занят",
}
def _ru_words(s):
    for k in sorted(GLOSS, key=len, reverse=True):
        s = re.sub(rf"\b{re.escape(k)}\b", GLOSS[k], s)
    return s

def cmd_decompile(a):
    p = a.file if os.path.isabs(a.file) else os.path.join(ROOT, a.file)
    if not os.path.isfile(p): print("нет файла " + a.file); return 1
    out = [f"# Подробный русский вид файла {a.file}",
           "# Сгенерировано qwr.py decompile. Машинный файл руками не редактировать: правь через EDT и пересобирай поставку.", ""]
    for raw in read(p).splitlines():
        s = raw.strip()
        if not s: out.append(""); continue
        if s.startswith("#"): out.append("Примечание: " + _ru_words(s[1:].strip())); continue
        m = re.match(r"SUB (\w+)", s)
        if m: out.append(f"## Подпрограмма {m.group(1)}"); continue
        if s == "CARD:BEGIN": out.append("Карточка роли (машиночитаемые поля):"); continue
        if s == "CARD:END": out.append("Конец карточки роли."); continue
        if s == "HUMAN-ONLY:BEGIN": out.append("Блок только для человека (рычаг владельца):"); continue
        if s == "HUMAN-ONLY:END": out.append("Конец блока только для человека."); continue
        m = re.match(r"ROLE (\w+)", s)
        if m: out.append(f"# Роль {m.group(1)}"); continue
        m = re.match(r"LABEL (\w+):?", s)
        if m: out.append(f"Метка {m.group(1)}:"); continue
        m = re.match(r"DIM (.+)", s)
        if m: out.append("Пусть " + _ru_words(m.group(1)) + " — вычислить и запомнить."); continue
        m = re.match(r"IF (.+?) THEN (.+)", s)
        if m: out.append(f"Если {_ru_words(m.group(1))}, то {_ru_words(m.group(2))}."); continue
        m = re.match(r"ELSEIF (.+?) THEN (.+)", s)
        if m: out.append(f"Иначе если {_ru_words(m.group(1))}, то {_ru_words(m.group(2))}."); continue
        m = re.match(r"ELSE (.+)", s)
        if m: out.append("Иначе " + _ru_words(m.group(1)) + "."); continue
        m = re.match(r"GOSUB (\w+)\.(\w+)(.*)", s)
        if m: out.append(f"Вызвать подпрограмму {m.group(2)} модуля {m.group(1)}{_ru_words(m.group(3))}."); continue
        m = re.match(r"GOTO (\w+)", s)
        if m: out.append(f"Переход к метке {m.group(1)} (только выходы и развилка)."); continue
        if s.startswith("RETURN"): out.append("Возврат из подпрограммы" + _ru_words(s[6:]) + "."); continue
        m = re.match(r"NEED (.+)", s)
        if m: out.append("Загрузить модуль " + _ru_words(m.group(1)) + " (по факту, не на входе)."); continue
        m = re.match(r"DENY (.+)", s)
        if m: out.append("Запрещено: " + _ru_words(m.group(1)) + "."); continue
        m = re.match(r"ASSERT (.+)", s)
        if m: out.append("Обязательная проверка: " + _ru_words(m.group(1)) + ". Нарушение — дефект, останов."); continue
        if s == "NEXT": out.append("Перейти к следующему кандидату или шагу."); continue
        m = re.match(r"([\w.]+)=(.*)", s)
        if m: out.append(f"Поле {m.group(1)}: {_ru_words(m.group(2))}"); continue
        out.append(_ru_words(s))
    print("\n".join(out))
    return 0

# ---------- block 12.4: flow (protocol graph lint) ----------
def _dsl_lines(txt):
    return [l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith("#")]

def _dsl_subs(lines):
    subs = {}; cur = None
    for s in lines:
        m = re.match(r"SUB (\w+)", s)
        if m: cur = m.group(1); subs[cur] = []
        elif cur is not None: subs[cur].append(s)
    return subs

def cmd_flow(a):
    checks = []
    def ck(name, ok, detail=""): checks.append((name, ok, detail))
    machine = {}
    moddir = os.path.join(BOT, "mod")
    modnames = sorted(f[:-4] for f in os.listdir(moddir) if f.endswith(".txt")) if os.path.isdir(moddir) else []
    for rel in ["qwr/bot/GATE.txt"] + [f"qwr/bot/roles/{r}.txt" for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]] \
             + [f"qwr/bot/mod/{m}.txt" for m in modnames]:
        p = os.path.join(ROOT, rel)
        if os.path.isfile(p): machine[rel] = _dsl_lines(read(p))
    allsubs = {}
    for rel, lines in machine.items():
        if rel.startswith("qwr/bot/mod/"):
            allsubs[rel[len("qwr/bot/mod/"):-4]] = _dsl_subs(lines)
    # 1. every GOSUB resolves to an existing SUB with RETURN
    bad = []
    for rel, lines in machine.items():
        for s in lines:
            m = re.match(r"GOSUB (\w+)\.(\w+)", s)
            if m:
                mod, sub = m.group(1), m.group(2)
                if mod not in allsubs or sub not in allsubs[mod] or not any(x.startswith("RETURN") for x in allsubs[mod][sub]):
                    bad.append(f"{rel}: {mod}.{sub}")
    ck("каждый GOSUB имеет SUB и RETURN", not bad, "; ".join(bad[:6]))
    # 2. labels defined and reachable; GOTO only to labels
    bad = []
    for rel, lines in machine.items():
        labels = {}
        for i, s in enumerate(lines):
            m = re.match(r"LABEL (\w+)", s)
            if m: labels[m.group(1)] = i
        adj = {i: [i + 1] for i in range(len(lines))}
        for i, s in enumerate(lines):
            m = re.search(r"\bGOTO (\w+)", s)
            if m:
                if m.group(1) not in labels: bad.append(f"{rel}: GOTO {m.group(1)} без метки")
                else: adj[i] = [labels[m.group(1)]] if s.startswith("GOTO") else [i + 1, labels[m.group(1)]]
            # NEXT (в т.ч. внутри IF) — fall-through к следующему кандидату, учтён adj[i]=[i+1]
        seen = set(); stack = [0]
        while stack:
            i = stack.pop()
            if i in seen or i >= len(lines): continue
            seen.add(i); stack.extend(adj.get(i, []))
        for name, i in labels.items():
            if i not in seen: bad.append(f"{rel}: метка {name} недостижима")
    ck("метки достижимы, GOTO определён", not bad, "; ".join(bad[:6]))
    # 3. fork complete, canonical order, single definition
    fork_defs = [mod for mod, subs in allsubs.items() if "FORK" in subs]
    ok = fork_defs == ["state"]
    order = []
    if ok:
        for s in allsubs["state"]["FORK"]:
            m = re.match(r"RETURN (\w+)", s)
            if m and m.group(1) in FORK_ORDER: order.append(m.group(1))
        ok = order == FORK_ORDER and any(re.match(r"ELSE RETURN EXIT", s) for s in allsubs["state"]["FORK"])
    ck("развилка полна, порядок канонический, определена один раз", ok, str(order))
    # 4. needs == GOSUB modules minus lazy (per role)
    bad = []
    for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD","EDT"]:
        rel = f"qwr/bot/roles/{r}.txt"
        if rel not in machine: continue
        c = card_text(r) or ""
        needs = set(n.strip() for n in parse_card_field(c, "needs").split(",") if n.strip())
        lazy = set(n.strip() for n in parse_card_field(c, "lazy").split(",") if n.strip())
        gos = set(m.group(1) for s in machine[rel] for m in [re.match(r"GOSUB (\w+)\.", s)] if m)
        if gos - lazy != needs: bad.append(f"{r}: GOSUB-lazy={sorted(gos - lazy)} needs={sorted(needs)}")
    ck("needs роли совпадает со списком GOSUB", not bad, "; ".join(bad[:4]))
    # 5. no path bypasses guard / check / publish
    bad = []
    for r in ["PLN","WRK","EUR","CHK","LIT","IDE","SYN","AUD"]:
        rel = f"qwr/bot/roles/{r}.txt"
        if rel not in machine: continue
        c = card_text(r) or ""
        writes_fix = any(p.strip().startswith("fixrealm/") for p in
                         (parse_card_field(c, "write") + "," + parse_card_field(c, "create_only")).split(","))
        body = "\n".join(machine[rel])
        if writes_fix:
            for req in ["GOSUB lock.GUARD", "GOSUB check.GATE", "GOSUB push.PUSH"]:
                if req not in body: bad.append(f"{r}: нет {req}")
    gate_body = "\n".join(machine.get("qwr/bot/GATE.txt", []))
    for req in ["GOSUB boot.RESUME", "GOSUB lock.GUARD", "GOSUB check.GATE", "GOSUB push.PUSH"]:
        if req not in gate_body: bad.append("GATE: нет " + req)
    ck("ни один путь не минует guard/precheck/lint/publish", not bad, "; ".join(bad[:6]))
    # 6. no backward GOTO without a bounded counter
    bad = []
    for rel, lines in machine.items():
        labels = {}
        for i, s in enumerate(lines):
            m = re.match(r"LABEL (\w+)", s)
            if m: labels[m.group(1)] = i
        for i, s in enumerate(lines):
            m = re.search(r"\bGOTO (\w+)", s)
            if m and m.group(1) in labels and labels[m.group(1)] < i:
                window = "\n".join(lines[max(0, i - 12):i + 1])
                if not (re.search(r"DIM \w+\s*=\s*0", window) and re.search(r"ASSERT \w+\s*<=", window)):
                    bad.append(f"{rel}: цикл без счётчика у {s}")
    ck("нет цикла без счётчика", not bad, "; ".join(bad[:4]))
    # 7. hard limit numbers live only in MANIFEST/code, not duplicated in DSL
    bad = []
    for rel, lines in machine.items():
        for s in lines:
            if re.search(r"\b(3000|6000|18000|12000|2500|1500|800|500)\b", s):
                bad.append(f"{rel}: {s[:60]}")
    ck("потолки не дублируются в DSL (единый источник MANIFEST)", not bad, "; ".join(bad[:4]))
    allok = True
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}\t{name}\t{detail}")
        allok = allok and ok
    print("FLOW " + ("OK" if allok else "FAIL"))
    return 0 if allok else 1

# ---------- block 26: P0 gates (этап 2) ----------
_SAFE_FUNCS = {"abs": abs, "min": min, "max": max, "sum": sum, "len": len, "round": round, "prod": math.prod}
_SAFE_MATH = {"sqrt", "floor", "ceil", "log", "log2", "log10", "exp", "sin", "cos", "tan", "prod", "fabs", "factorial"}

def _safe_eval(expr, row):
    """P0-11: AST-интерпретатор с белым списком операций вместо eval (закрывает ().__class__...)."""
    tree = ast.parse(expr, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 2000: raise ValueError("предикат слишком сложен")
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant):
            if isinstance(n.value, (int, float, bool, str)) or n.value is None: return n.value
            raise ValueError("константа запрещена")
        if isinstance(n, ast.Name):
            if n.id in row: return row[n.id]
            if n.id in _SAFE_FUNCS: return _SAFE_FUNCS[n.id]
            if n.id == "math": return math
            raise ValueError("имя не из данных: " + n.id)
        if isinstance(n, ast.BinOp):
            l, r = ev(n.left), ev(n.right); op = n.op
            if isinstance(op, ast.Add): return l + r
            if isinstance(op, ast.Sub): return l - r
            if isinstance(op, ast.Mult): return l * r
            if isinstance(op, ast.Div): return l / r
            if isinstance(op, ast.FloorDiv): return l // r
            if isinstance(op, ast.Mod): return l % r
            if isinstance(op, ast.Pow):
                if isinstance(r, (int, float)) and abs(r) > 1000: raise ValueError("степень слишком велика")
                return l ** r
            raise ValueError("оператор запрещён")
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            if isinstance(n.op, ast.UAdd): return +v
            if isinstance(n.op, ast.USub): return -v
            if isinstance(n.op, ast.Not): return not v
            raise ValueError("унарный оператор запрещён")
        if isinstance(n, ast.BoolOp):
            vals = [ev(v) for v in n.values]
            return all(vals) if isinstance(n.op, ast.And) else any(vals)
        if isinstance(n, ast.Compare):
            left = ev(n.left); res = True
            for op, comp in zip(n.ops, n.comparators):
                right = ev(comp)
                if isinstance(op, ast.Eq): ok = left == right
                elif isinstance(op, ast.NotEq): ok = left != right
                elif isinstance(op, ast.Lt): ok = left < right
                elif isinstance(op, ast.LtE): ok = left <= right
                elif isinstance(op, ast.Gt): ok = left > right
                elif isinstance(op, ast.GtE): ok = left >= right
                elif isinstance(op, ast.In): ok = left in right
                elif isinstance(op, ast.NotIn): ok = left not in right
                else: raise ValueError("сравнение запрещено")
                res = res and ok; left = right
            return res
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id in _SAFE_FUNCS: fn = _SAFE_FUNCS[f.id]
            elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "math" and f.attr in _SAFE_MATH:
                fn = getattr(math, f.attr)
            else: raise ValueError("вызов запрещён")
            return fn(*[ev(x) for x in n.args])
        if isinstance(n, (ast.Tuple, ast.List)): return [ev(e) for e in n.elts]
        raise ValueError("узел запрещён: " + type(n).__name__)
    return ev(tree)

def _guard_write(a, paths, intent, task=None):
    """P0-5: роль и владелец обязательны, guard не опционален."""
    role = getattr(a, "role", None); owner = getattr(a, "owner", None)
    if not role or not owner:
        print("1 роль и владелец обязательны (guard не опционален)"); return 1
    rc, msg = guard_check(role, owner, paths, intent, task or getattr(a, "task", None), getattr(a, "content_file", None), getattr(a, "api", None))
    if rc != 0: print(msg)
    return rc

def _prf_grounds(cid, by):
    """P0-8: prf = письменное доказательство + закрытая CHK ДРУГИМ агентом (V<n>.md, владелец ≠ автор, непустое тело)."""
    idx = index_rows()
    if cid not in idx: return False, "1 нет карточки " + cid
    c = idx[cid]
    cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
    if not (cp and os.path.isfile(cp)): return False, "1 prf: нет файла карточки " + cid
    txt = read(cp)
    m = re.search(r"##\s*Доказательство\s*\n(.+?)(?:\n##|\Z)", txt, re.S | re.I)
    proof_body = m.group(1).strip() if m else ""
    if len(proof_body) < 10: return False, "1 prf требует письменного доказательства в карточке (непустой раздел)"
    owner = c[11] if len(c) > 11 else ""
    dd = os.path.join(FIX, "data"); closed = False
    if os.path.isdir(dd):
        for f in os.listdir(dd):
            if not re.match(r"V\d+\.md$", f): continue
            vt = read(os.path.join(dd, f))
            if not re.search(r"\b" + re.escape(cid) + r"\b", vt): continue
            mo = re.search(r"(?:владелец|owner)\s*:\s*(\S+)", vt)
            vowner = mo.group(1) if mo else ""
            if not vowner or vowner == owner or vowner == by: continue
            body = "\n".join(l for l in vt.splitlines()
                             if not l.startswith("#") and not re.match(r"(?:владелец|owner)\s*:", l)).strip()
            if len(body) >= 10: closed = True; break
    if not closed:
        return False, "1 prf требует закрытой CHK другим агентом: data/V<n>.md, владелец ≠ автор, непустое тело"
    return True, "0"

def _ref_grounds(cid, counter=None):
    """P0-9: ref = явный артефакт-контрпример (контрпример/противоречие + номер + непустое тело)."""
    dd = os.path.join(FIX, "data"); cands = []
    if counter:
        cp = counter if os.path.isabs(counter) else os.path.join(ROOT, counter)
        if os.path.isfile(cp): cands.append(cp)
    if os.path.isdir(dd):
        for f in os.listdir(dd):
            if re.match(r"(?:V\d+|COUNTER-\d+|REF-\d+|PRECHECK-\d+)\.md$", f): cands.append(os.path.join(dd, f))
    for p in cands:
        t = read(p)
        if not re.search(r"\b" + re.escape(cid) + r"\b", t): continue
        if not re.search(r"контрпример|противоречие", t, re.I): continue
        body = "\n".join(l for l in t.splitlines() if not l.startswith("#")).strip()
        if len(body) >= 10: return True, "0"
    return False, "1 ref требует артефакта-контрпримера (data/V<n>.md|COUNTER|REF|PRECHECK: «контрпример/противоречие» + " + cid + ", непустое тело)"

def _truth_gate(cid, old, new, by, counter=None):
    """P0-10: гейт переходов истины в index append."""
    if new not in TRUTHS: return False, "1 истина не из набора def prf emp hyp opn ref ann"
    if old == "def" and new != "def": return False, "1 def не меняет истину"
    if new == "ann": return False, "1 ann ставится только каскадом"
    if new == "prf" and old != "prf": return _prf_grounds(cid, by)
    if new == "ref" and old != "ref": return _ref_grounds(cid, counter)
    if old == "prf" and new in ("emp", "hyp", "opn"): return False, "1 понижение prf без каскада/контрпримера запрещено"
    return True, "0"

def _publish_gate(a):
    """P0-1/2/3: общий гейт publish и merge — реальное состояние из отчёта, фиксация этапа, precheck-самопроверка, lint."""
    rp = os.path.join(BOT, "a2a", "last_report.json")
    if not os.path.isfile(rp):
        print("ОТКАЗ: этап не зафиксирован отчётом (report) — публиковать нечего"); return 1
    try: rec = json.loads(read(rp))
    except Exception: rec = {}
    state = rec.get("state", ""); verdict = rec.get("verdict", "")
    if getattr(a, "state", None) and a.state != state:
        print("ОТКАЗ: --state расходится с зафиксированным отчётом"); return 1
    if getattr(a, "verdict", None) and a.verdict != verdict:
        print("ОТКАЗ: --verdict расходится с зафиксированным отчётом"); return 1
    if state != "ЗЕЛЕНО" or verdict != "ПУБЛИКОВАТЬ":
        print("ОТКАЗ: пуш только при СОСТОЯНИЕ ЗЕЛЕНО и ВЕРДИКТ ПУБЛИКОВАТЬ (из отчёта)"); return 1
    rc = cmd_manifest(argparse.Namespace(check=True, build=None))
    if rc == 3: print("ОТКАЗ: манифест устарел (ОБНОВЛЕНИЕ) — выполни resume"); return 1
    if rc != 0: print("ОТКАЗ: манифест не сошёлся"); return 1
    rows = index_rows()
    cards = [f for f in os.listdir(os.path.join(FIX, "cards")) if f.endswith(".md")] if os.path.isdir(os.path.join(FIX, "cards")) else []
    jp = os.path.join(FIX, "JOURNAL.md")
    jlines = [l for l in read(jp).splitlines() if l.strip()] if os.path.isfile(jp) else []
    if not cards: print("ОТКАЗ: фиксация этапа — нет карточки/вердикта"); return 1
    if not rows: print("ОТКАЗ: фиксация этапа — INDEX пуст"); return 1
    if not jlines: print("ОТКАЗ: фиксация этапа — JOURNAL пуст"); return 1
    has_data = False
    for i, c in rows.items():
        dp = os.path.join(ROOT, c[6]) if len(c) > 6 and c[6] else None
        if dp and os.path.isfile(dp): has_data = True
        if c[1] in ("prf", "emp") and dp and os.path.isfile(dp):
            cp = os.path.join(ROOT, c[5]) if len(c) > 5 and c[5] else None
            if cp and os.path.isfile(cp) and not re.search(r"самопроверка", read(cp), re.I):
                print(f"ОТКАЗ: precheck-фиксация — карточка {i} без раздела Самопроверка"); return 1
    if not has_data: print("ОТКАЗ: фиксация этапа — нет data-артефакта"); return 1
    if cmd_lint(argparse.Namespace()) != 0:
        print("ОТКАЗ: lint дефекты, не публиковать, править"); return 1
    return 0

# ---------- block 27: P1 helpers (этап 3) ----------
def _git_version_ok(ver):
    m = re.search(r"git version (\d+)\.(\d+)", ver or "")
    if not m: return False
    return (int(m.group(1)), int(m.group(2))) >= (2, 28)

def _git_supports_b():
    try:
        r = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if _git_version_ok(r.stdout): return True, "git>=2.28"
        return False, "git<2.28 (init -b не поддержан)"
    except Exception:
        return False, "git недоступен"

def _renew_lease(owner, task=None):
    """P1-22: продление аренды 60 мин при активности агента (local)."""
    ld = locks_dir()
    if not os.path.isdir(ld): return
    for f in os.listdir(ld):
        if not f.endswith(".json"): continue
        p = os.path.join(ld, f)
        try: m = json.loads(read(p))
        except Exception: continue
        if m.get("owner") != owner: continue
        if task and m.get("task") != task: continue
        m["born_at"] = now()
        write(p, json.dumps(m, ensure_ascii=False))

def _append_shared(path, line, retries=3):
    """P1-15 / G9: read-append-readback, точная строка (не подстрока), чужие целы, до 3 попыток."""
    before = read(path).splitlines() if os.path.isfile(path) else []
    for _ in range(retries):
        append(path, line + "\n")
        after = read(path).splitlines()
        if line in after and all(b in after for b in before):
            return True
    return False

def _regen_index_md():
    """P2-32: INDEX.md перегенерируется после каждой мутации INDEX.tsv (тихо)."""
    import contextlib, io as _io
    with contextlib.redirect_stdout(_io.StringIO()):
        cmd_index(argparse.Namespace(sub="md"))

def _regen_ceiling_md():
    """P2-32: CEILING.md перегенерируется после мутаций потолков (тихо)."""
    import contextlib, io as _io
    with contextlib.redirect_stdout(_io.StringIO()):
        cmd_ceiling(argparse.Namespace(sub="md"))
```

## Футер

```json
{"part": 3, "of": 5, "composite": "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31", "files": [{"path": "qwr/bot/bin/qwr.py", "frag": [1, 3], "bytes": 293465, "sha256": "3c5a68dfa597089124c598bf3959eaf8817c8d2bec9c53de989e699085b15f9b"}], "prev": "QWR_v1.1_MONVOL2.md", "next": "QWR_v1.1_MONVOL4.md"}
```
