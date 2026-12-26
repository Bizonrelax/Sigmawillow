# -*- coding: utf-8 -*-
"""Этап 2 — P0-1..P0-11. Патч кода qwr.py + карточек ролей. Идемпотентность не гарантируется:
запускать на копии baseline b27 (work/baseline_b27)."""
import ast, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f"ожидал {n}, нашёл {c}: {old[:80]!r}"
    src = src.replace(old, new)

# ---------- блок 26: общие гейты P0 ----------
HELPERS = '''# ---------- block 26: P0 gates (этап 2) ----------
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
    rc, msg = guard_check(role, owner, paths, intent, task or getattr(a, "task", None), getattr(a, "content_file", None))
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
    m = re.search(r"##\\s*Доказательство\\s*\\n(.+?)(?:\\n##|\\Z)", txt, re.S | re.I)
    proof_body = m.group(1).strip() if m else ""
    if len(proof_body) < 10: return False, "1 prf требует письменного доказательства в карточке (непустой раздел)"
    owner = c[11] if len(c) > 11 else ""
    dd = os.path.join(FIX, "data"); closed = False
    if os.path.isdir(dd):
        for f in os.listdir(dd):
            if not re.match(r"V\\d+\\.md$", f): continue
            vt = read(os.path.join(dd, f))
            if not re.search(r"\\b" + re.escape(cid) + r"\\b", vt): continue
            mo = re.search(r"(?:владелец|owner)\\s*:\\s*(\\S+)", vt)
            vowner = mo.group(1) if mo else ""
            if not vowner or vowner == owner or vowner == by: continue
            body = "\\n".join(l for l in vt.splitlines()
                             if not l.startswith("#") and not re.match(r"(?:владелец|owner)\\s*:", l)).strip()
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
            if re.match(r"(?:V\\d+|COUNTER-\\d+|REF-\\d+|PRECHECK-\\d+)\\.md$", f): cands.append(os.path.join(dd, f))
    for p in cands:
        t = read(p)
        if not re.search(r"\\b" + re.escape(cid) + r"\\b", t): continue
        if not re.search(r"контрпример|противоречие", t, re.I): continue
        body = "\\n".join(l for l in t.splitlines() if not l.startswith("#")).strip()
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
            ctxt = read(cp) if cp and os.path.isfile(cp) else ""
            if not re.search(r"самопроверка", ctxt, re.I):
                print(f"ОТКАЗ: precheck-фиксация — карточка {i} без раздела Самопроверка"); return 1
    if not has_data: print("ОТКАЗ: фиксация этапа — нет data-артефакта"); return 1
    if cmd_lint(argparse.Namespace()) != 0:
        print("ОТКАЗ: lint дефекты, не публиковать, править"); return 1
    return 0

'''
rep("# ---------- block 2: depend / cascade ----------\n", HELPERS + "# ---------- block 2: depend / cascade ----------\n")

# ---------- P0-11: precheck eval -> safe ----------
rep('    ns = {"__builtins__": {}, "abs": abs, "min": min, "max": max, "sum": sum, "len": len, "math": math, "prod": math.prod}\n', '')
rep("            if eval(predicate, ns, row): passed += 1", "            if _safe_eval(predicate, row): passed += 1")

# ---------- P0-4: guard task from lock ----------
rep('''    held = any(m.get("role") == role and m.get("owner") == owner for m in read_locks())
    if role == "EDT":''',
'''    held_lock = next((m for m in read_locks() if m.get("role") == role and m.get("owner") == owner), None)
    held = held_lock is not None
    lock_task = (held_lock or {}).get("task") or ""
    if task and lock_task and task != lock_task:
        return 1, f"1 задача из замка {lock_task}, не из CLI {task}"
    task = lock_task or task
    if role == "EDT":''')
rep('''        m = re.search(r"cards/A(\\d+)\\.md$", p)
        if m and task:
            meta = task_meta(task) or {}
            if int(m.group(1)) not in block_numbers(meta.get("block", "")):
                return 1, f"1 номер вне блока {p}"''',
'''        m = re.search(r"cards/A(\\d+)\\.md$", p)
        if m:
            if not task: return 1, f"1 карточка без задачи в замке {p}"
            meta = task_meta(task) or {}
            if int(m.group(1)) not in block_numbers(meta.get("block", "")):
                return 1, f"1 номер вне блока {p}"''')

# ---------- P0-7: claim counts ALL live locks ----------
rep('            live = [m for m in remote if lock_live(m) and m.get("role") != role]',
    '            live = [m for m in remote if lock_live(m)]')
rep('        live = [m for m in read_locks() if lock_live(m) and m.get("role") != role]',
    '        live = [m for m in read_locks() if lock_live(m)]')
# fork: agents_max early exit
rep('''    busy = set(sl.get("roles", {}))
    ready = sl.get("ready", [])
    def free(r): return r not in busy''',
'''    busy = set(sl.get("roles", {}))
    ready = sl.get("ready", [])
    if sl.get("agents", 0) >= CEILINGS["agents_max"]:
        return "ОТЧЁТ", "лимит агентов — отчёт и выход", "agents_max"
    def free(r): return r not in busy''')

# ---------- P0-5/6: depend ----------
rep('''    if a.sub == "add":
        if getattr(a, "role", None):
            rc, msg = guard_check(a.role, a.owner, ["fixrealm/DEPEND.tsv"], "append", getattr(a, "task", None))
            if rc != 0: print(msg); return rc
        cid = a.id''',
'''    if a.sub == "add":
        rc = _guard_write(a, ["fixrealm/DEPEND.tsv"], "append")
        if rc: return rc
        cid = a.id''')

# ---------- P0-5/6/8/9: cascade ----------
rep('''    if getattr(a, "role", None):
        rc, msg = guard_check(a.role, a.owner, ["fixrealm/INDEX.tsv", "fixrealm/data/CASCADE-x.md"], "append")
        if rc != 0: print(msg); return rc
    dependents = set(); frontier = [cid]''',
'''    rc = _guard_write(a, ["fixrealm/INDEX.tsv", "fixrealm/DEPEND.tsv"], "append")
    if rc: return rc
    rc = _guard_write(a, ["fixrealm/data/CASCADE-x.md"], "create")
    if rc: return rc
    dependents = set(); frontier = [cid]''')
rep('''    if a.verdict == "ref":
        if idx[cid][1] != "ref":''',
'''    if a.verdict == "ref":
        ok, msg = _ref_grounds(cid, getattr(a, "counter", None))
        if not ok: print(msg); return 1
        if idx[cid][1] != "ref":''')
rep('''    if a.verdict == "prf":
        if idx[cid][1] != "prf": print("1 карточка не prf в INDEX"); return 1
        cp = os.path.join(ROOT, idx[cid][5]) if len(idx[cid]) > 5 else None
        proof = cp and os.path.isfile(cp) and re.search(r"доказательство", read(cp), re.I)
        closed = False
        dd = os.path.join(FIX, "data")
        if os.path.isdir(dd):
            for f in os.listdir(dd):
                if re.match(r"V\\d+\\.md$", f) and cid in read(os.path.join(dd, f)): closed = True
        for t in all_tasks():
            if t.get("status") == "done" and cid in json.dumps(t, ensure_ascii=False): closed = True
        if not proof or not closed:
            print("1 prf требует письменного доказательства плюс закрытой CHK другим агентом"); return 1''',
'''    if a.verdict == "prf":
        if idx[cid][1] != "prf": print("1 карточка не prf в INDEX"); return 1
        ok, msg = _prf_grounds(cid, a.by)
        if not ok: print(msg); return 1''')

# ---------- P0-5: branch ----------
rep('''    if a.sub == "new":
        depth = 1''',
'''    if a.sub == "new":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        depth = 1''')
rep('''    if a.sub == "return":
        if a.point not in br: print("1 нет точки " + a.point); return 1''',
'''    if a.sub == "return":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        if a.point not in br: print("1 нет точки " + a.point); return 1''')
rep('''    if a.sub == "exhaust":
        if a.point not in br: print("1 нет точки " + a.point); return 1''',
'''    if a.sub == "exhaust":
        rc = _guard_write(a, ["fixrealm/BRANCH.tsv"], "append")
        if rc: return rc
        if a.point not in br: print("1 нет точки " + a.point); return 1''')

# ---------- P0-5: ceiling ----------
rep('''    if a.sub == "set":
        key = a.key
        if key in HARD_KEYS:
            print("1 жёсткий потолок не поднимается рычагом (только EDT правкой протокола)"); return 1''',
'''    if a.sub == "set":
        key = a.key
        if key in HARD_KEYS:
            print("1 жёсткий потолок не поднимается рычагом (только EDT правкой протокола)"); return 1
        if not getattr(a, "owner_lever", False):
            if getattr(a, "role", None) != "PLN": print("1 потолок рычагом ставит PLN"); return 1
            rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
            if rc: return rc''')
rep('''        if getattr(a, "role", None):
            rc, msg = guard_check(a.role, a.owner, ["qwr/bot/a2a/ceiling.tsv", "fixrealm/data/CEIL-x.tsv"], "append")
            if rc != 0: print(msg); return rc
        append(cp, f"{now()}\\t{key}\\t{new_s}''',
'''        rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
        if rc: return rc
        rc = _guard_write(a, ["fixrealm/data/CEIL-x.tsv"], "create")
        if rc: return rc
        append(cp, f"{now()}\\t{key}\\t{new_s}''')
rep('''    if a.sub == "close":
        target = None''',
'''    if a.sub == "close":
        rc = _guard_write(a, ["qwr/bot/a2a/ceiling.tsv"], "append")
        if rc: return rc
        target = None''')

# ---------- P0-5: intake ----------
rep('''    n = next_data_num("INTAKE")
    draft = os.path.join(dd, f"INTAKE-{n}.tsv")''',
'''    n = next_data_num("INTAKE")
    rc = _guard_write(a, [f"fixrealm/data/INTAKE-{n}.tsv"], "create")
    if rc: return rc
    draft = os.path.join(dd, f"INTAKE-{n}.tsv")''')

# ---------- P0-5: cost ----------
rep('''    n = next_data_num("COST")
    branch = meta.get("branch", a.task)
    write(os.path.join(FIX, "data", f"COST-{n}.tsv"),''',
'''    n = next_data_num("COST")
    rc = _guard_write(a, [f"fixrealm/data/COST-{n}.tsv"], "create")
    if rc: return rc
    branch = meta.get("branch", a.task)
    write(os.path.join(FIX, "data", f"COST-{n}.tsv"),''')

# ---------- P0-5: task ----------
rep('''    if a.sub == "new":
        if a.role != "PLN": print("1 задачи создаёт только PLN"); return 1
        if not a.cost:''',
'''    if a.sub == "new":
        if a.role != "PLN": print("1 задачи создаёт только PLN"); return 1
        rc = _guard_write(a, [f"qwr/bot/a2a/tasks/{a.id}.tsv", "qwr/bot/a2a/ledger.tsv"], "create")
        if rc: return rc
        if not a.cost:''')
rep('''    if a.sub == "status":
        meta = task_meta(a.id)
        if not meta: print("1 нет задачи"); return 1
        held = any(m.get("task")==a.id and m.get("owner")==a.owner for m in read_locks())
        if not held: print("1 нет захвата задачи"); return 1''',
'''    if a.sub == "status":
        meta = task_meta(a.id)
        if not meta: print("1 нет задачи"); return 1
        held = any(m.get("task")==a.id and m.get("owner")==a.owner for m in read_locks())
        if not held: print("1 нет захвата задачи"); return 1
        rc = _guard_write(a, [f"qwr/bot/a2a/tasks/{a.id}.tsv"], "append", task=a.id)
        if rc: return rc''')

# ---------- P0-5/10: index append ----------
rep('''    if a.sub == "append":
        row = a.row
        append(ip, row.rstrip("\\n") + "\\n")''',
'''    if a.sub == "append":
        rc = _guard_write(a, ["fixrealm/INDEX.tsv"], "append")
        if rc: return rc
        row = a.row or ""
        cells = row.rstrip("\\n").split("\\t")
        if len(cells) < 3: print("1 строка INDEX: минимум id истина новизна"); return 1
        cid, new_truth, nov = cells[0], cells[1], cells[2]
        if nov not in NOVELTY: print("1 новизна не из набора cls knw nfd unc"); return 1
        prev = index_rows().get(cid)
        old = prev[1] if prev else ""
        ok, msg = _truth_gate(cid, old, new_truth, getattr(a, "by", None) or getattr(a, "owner", ""), getattr(a, "counter", None))
        if not ok: print(msg); return 1
        append(ip, row.rstrip("\\n") + "\\n")''')

# ---------- P0-5: journal / inbox ----------
rep('''def cmd_journal(a):
    jp = os.path.join(FIX, "JOURNAL.md")''',
'''def cmd_journal(a):
    rc = _guard_write(a, ["fixrealm/JOURNAL.md"], "append")
    if rc: return rc
    jp = os.path.join(FIX, "JOURNAL.md")''')
rep('''def cmd_inbox(a):
    msg = {"from":a.frm,"to":a.to,"kind":a.kind,"text":a.text,"at":now()}''',
'''def cmd_inbox(a):
    rc = _guard_write(a, ["qwr/bot/a2a/inbox.jsonl"], "append")
    if rc: return rc
    msg = {"from":a.owner,"to":a.to,"kind":a.kind,"text":a.text,"at":now()}''')

# ---------- P0-2/3: report records state; publish/merge gate ----------
rep('''    append(os.path.join(BOT, "a2a", "last.tsv"), f"{a.role}\\t{now()}\\n")
    print("\\n".join(lines)); return 0''',
'''    append(os.path.join(BOT, "a2a", "last.tsv"), f"{a.role}\\t{now()}\\n")
    write(os.path.join(BOT, "a2a", "last_report.json"), json.dumps(
        {"role": a.role, "owner": a.owner, "task": a.task or "", "state": a.state or "ЗЕЛЕНО",
         "verdict": a.verdict or "ПУБЛИКОВАТЬ", "reason": a.reason or "", "at": now()}, ensure_ascii=False))
    print("\\n".join(lines)); return 0''')
rep('''def cmd_publish(a):
    if (a.state or "") != "ЗЕЛЕНО" or (a.verdict or "") != "ПУБЛИКОВАТЬ":
        print("ОТКАЗ: пуш только при СОСТОЯНИЕ ЗЕЛЕНО и ВЕРДИКТ ПУБЛИКОВАТЬ"); return 1
    rc = cmd_manifest(argparse.Namespace(check=True, build=None))
    if rc == 3:
        print("ОТКАЗ: манифест устарел (ОБНОВЛЕНИЕ) — выполни resume, затем публикуй"); return 1
    if rc != 0:
        print("ОТКАЗ: манифест не сошёлся, записей не делать"); return 1
    if cmd_lint(argparse.Namespace()) != 0:
        print("ОТКАЗ: lint дефекты, не публиковать, править"); return 1
    if a.api == "github":''',
'''def cmd_publish(a):
    rc = _publish_gate(a)
    if rc: return rc
    if a.api == "github":''')
rep('''    print("PUSH OK (local) — СТОП: исследование в этом сообщении завершено"); return 0''',
'''    print("LOCAL: пуш не выполнялся (api=local); этап зафиксирован — СТОП: исследование в этом сообщении завершено"); return 0''')
rep('''def cmd_merge(a):
    tok = os.environ.get("QWR_TOKEN")''',
'''def cmd_merge(a):
    rc = _publish_gate(a)
    if rc: return rc
    tok = os.environ.get("QWR_TOKEN")''')
# lever ПУБЛИКУЙ: read real state, do not force
rep('''    if cmd == "ПУБЛИКУЙ":
        a.state = "ЗЕЛЕНО"; a.verdict = "ПУБЛИКОВАТЬ"; a.api = "local"; a.repo = None; a.message = None
        return cmd_publish(a)''',
'''    if cmd == "ПУБЛИКУЙ":
        a.state = None; a.verdict = None; a.repo = None; a.message = None
        return cmd_publish(a)''')
# lever ceiling: owner authority bypass
for old in ['return cmd_ceiling(argparse.Namespace(sub="set", key="ops", value=parts[2],',
            'return cmd_ceiling(argparse.Namespace(sub="set", key="tokens", value=parts[2],',
            'return cmd_ceiling(argparse.Namespace(sub="set", key="ops", value=parts[1], scope="global",',
            'return cmd_ceiling(argparse.Namespace(sub="set", key="auto",']:
    rep(old, old.replace('argparse.Namespace(sub="set",', 'argparse.Namespace(owner_lever=True, sub="set",'))
# precheck internal cascade: pass role/owner/counter
rep('''                cmd_cascade(argparse.Namespace(id=a.id, verdict="ref", by=getattr(a, "by", "agent"),
                                               reason=f"противоречие с {a.against}, PRECHECK-{n}", role=None, owner=None))''',
'''                cmd_cascade(argparse.Namespace(id=a.id, verdict="ref", by=getattr(a, "by", "agent"),
                                               reason=f"противоречие с {a.against}, PRECHECK-{n}",
                                               role=getattr(a, "role", None), owner=getattr(a, "owner", None),
                                               counter=os.path.join(FIX, "data", f"PRECHECK-{n}.md")))''')

# ---------- CLI additions ----------
rep('''    for x in ["--point","--card","--question","--parent","--angle","--reason","--status","--by"]: brp.add_argument(x)''',
'''    for x in ["--point","--card","--question","--parent","--angle","--reason","--status","--by","--role","--owner"]: brp.add_argument(x)''')
rep('''    ik = sub.add_parser("intake"); ik.add_argument("--source", required=True); ik.add_argument("--repo")''',
'''    ik = sub.add_parser("intake"); ik.add_argument("--source", required=True); ik.add_argument("--repo")
    ik.add_argument("--role"); ik.add_argument("--owner")''')
rep('''    for x in ["--task","--ops","--sec","--tokens","--tokens-est","--by","--branch"]: co.add_argument(x)''',
'''    for x in ["--task","--ops","--sec","--tokens","--tokens-est","--by","--branch","--role","--owner"]: co.add_argument(x)''')
rep('''    ix = sub.add_parser("index"); ix.add_argument("sub", choices=["append","md","check"]); ix.add_argument("--row")''',
'''    ix = sub.add_parser("index"); ix.add_argument("sub", choices=["append","md","check"]); ix.add_argument("--row")
    for x in ["--role","--owner","--by","--counter"]: ix.add_argument(x)''')
rep('''    j = sub.add_parser("journal"); j.add_argument("--text", required=True); j.add_argument("--by", required=True)''',
'''    j = sub.add_parser("journal"); j.add_argument("--text", required=True); j.add_argument("--by", required=True)
    j.add_argument("--role"); j.add_argument("--owner")''')
rep('''    ib.add_argument("--kind", required=True); ib.add_argument("--text", required=True)''',
'''    ib.add_argument("--kind", required=True); ib.add_argument("--text", required=True)
    ib.add_argument("--role"); ib.add_argument("--owner")''')
rep('''    cs.add_argument("--by", required=True); cs.add_argument("--reason"); cs.add_argument("--role"); cs.add_argument("--owner")''',
'''    cs.add_argument("--by", required=True); cs.add_argument("--reason"); cs.add_argument("--role"); cs.add_argument("--owner"); cs.add_argument("--counter")''')
rep('''    pc.add_argument("--etalon"); pc.add_argument("--against"); pc.add_argument("--id"); pc.add_argument("--by")''',
'''    pc.add_argument("--etalon"); pc.add_argument("--against"); pc.add_argument("--id"); pc.add_argument("--by")
    pc.add_argument("--role"); pc.add_argument("--owner")''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("qwr.py P0 patched:", len(src.encode()), "bytes")

# ---------- карточки ролей: пополнение прав (P0-6) ----------
ROLES_DIR = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "roles")
W = {"DEPEND": "fixrealm/DEPEND.tsv", "BRANCH": "fixrealm/BRANCH.tsv",
     "ceiling": "qwr/bot/a2a/ceiling.tsv", "INDEX": "fixrealm/INDEX.tsv"}
C = {"CASCADE": "fixrealm/data/CASCADE-*", "CEIL": "fixrealm/data/CEIL-*",
     "COST": "fixrealm/data/COST-*", "PRECHECK": "fixrealm/data/PRECHECK-*", "INTAKE": "fixrealm/data/INTAKE-*"}
PERM = {
 "PLN": (["DEPEND","BRANCH","ceiling"], ["CASCADE","CEIL","COST","PRECHECK","INTAKE"]),
 "WRK": (["DEPEND","ceiling"], []),
 "EUR": (["DEPEND","BRANCH","ceiling"], []),
 "IDE": (["DEPEND","ceiling"], []),
 "CHK": (["INDEX","DEPEND","ceiling"], ["CASCADE","PRECHECK","COST","CEIL"]),
 "LIT": (["ceiling"], ["INTAKE","COST","CEIL"]),
 "SYN": (["ceiling"], ["COST","CEIL"]),
 "AUD": (["INDEX","DEPEND","ceiling"], ["CASCADE","COST","CEIL"]),
}
for role, (wk, ck) in PERM.items():
    p = os.path.join(ROLES_DIR, role + ".txt")
    t = open(p, encoding="utf-8").read()
    def add_line(text, prefix, keys, mapping):
        m = re.search(rf"^{prefix}=(.*)$", text, re.M)
        assert m, f"{role}: нет {prefix}"
        cur = [x for x in m.group(1).split(",") if x]
        for k in keys:
            v = mapping[k]
            if v not in cur: cur.append(v)
        return text[:m.start()] + f"{prefix}=" + ",".join(cur) + text[m.end():]
    t = add_line(t, "write", wk, W)
    t = add_line(t, "create_only", ck, C)
    open(p, "w", encoding="utf-8").write(t)
    print(f"card {role}: write+{wk} create+{ck}")
print("STAGE2 CODE OK")
