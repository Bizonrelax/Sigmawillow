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
VOL_HUMAN = ["README.md", "qwr/GUIDE.md", "SELFTEST.md", ".gitignore"]
VOL_CONTRACT = [
    "manifest — sha256 состава: CORRUPT/UPDATE/OK",
    "tokens — оценка байт→токенов, не счётчик платформы",
    "dict — %s из TERMS, lint кодов; card/need — карточка, needs+lazy",
    "init — каркас идемпотентно; slice — срез (кэш дрейфа по INDEX: P1-12)",
    "resume — init+manifest+doctor+развилка; первая команда агента",
    "upgrade — манифест, карантин MONOLITH/MONVOL, .gitignore",
    "unpack — монолит без фрагментов по маркерам «Файл `путь`»",
    "vol pack/check/join/renumber/diff — части монолита (блок 25)",
    "migrate — наследие; decompile — русский вид DSL; flow — граф, 7 проверок (GOTO в IF слеп: P1-17)",
    "depend — основания; cascade — ref/prf по DEPEND (гейтов нет: P0-8/9/10)",
    "branch — ветки/возвраты (return без роли/статуса: P1-21); budget — оценка против потолка",
    "ceiling — мягкие потолки; intake — черновик источника, только чтение",
    "cost — расход record/stats; claim/release — захват/освобождение (фильтр роли обходит лимит: P0-7)",
    "guard — права по путям/intent (задача из --task, роль опциональна: P0-4/5/6)",
    "task — new/status/get (ceiling сам: P1-18); index/journal/birth/inbox — append-only (P0-10, P1-15)",
    "park — заморозка; report — <=30 строк (дефолт ЗЕЛЕНО: P1-19)",
    "lever — приказы (ПУБЛИКУЙ форсит ЗЕЛЕНО: P0-2); publish/merge — пуш (гейт неполон: P0-1/2/3)",
    "prior/card-get — прошлые карточки; precheck — на данных (eval обходится: P0-11)",
    "lint — фиксации (LaTeX/циклы/короткий INDEX не ловит: P1-14/16); doctor — структура/бюджеты/состав/flow/манифест",
    "selftest — золотые A–G+V на синтетике, без сети",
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
    "P0-1…P0-11 — qwr.py (merge, publish, guard, claim, cascade, index, precheck): открыты, этап 2.",
    "P1-12…P1-27 — qwr.py: открыты, этап 3.",
    "P2-28/29/33 — SELFTEST.md; P2-30/32/34/35/36 — qwr.py и доки: открыты, этап 4.",
    "P2-31 — закрыт блоком 25 (vol). Доп. вне C: недетерминизм теста 15.11 — исправлен фильтром INTAKE-<n>.tsv.",
    "Принадлежность дефекта части — по карте частей.",
]

def _vol_permatrix():
    D0 = ["qwr/bot/GATE.txt", "qwr/bot/roles/*", "qwr/bot/mod/*", "qwr/bot/dict/*",
          "qwr/bot/bin/*", "MANIFEST.json", "README.md", "SELFTEST.md", "qwr/GUIDE.md"]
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
            "C0=a2a/births/*,a2a/locks/*; D0=bot/{GATE.txt,roles/*,mod/*,dict/*,bin/*},MANIFEST.json,README.md,SELFTEST.md,qwr/GUIDE.md.",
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
    L += ["Потолки безопасности и экономические дефолты (мягкий предметный бюджет — в a2a/ceiling.tsv):",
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
    need_arg = {"check": "file", "join": "dir", "renumber": "dir"}.get(a.sub)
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
    return 2
