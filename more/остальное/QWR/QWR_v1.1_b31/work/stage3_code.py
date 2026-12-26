# -*- coding: utf-8 -*-
"""Этап 3 — P1-12..P1-27. Патч кода qwr.py. Запускать на копии baseline b28."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f"ожидал {n}, нашёл {c}: {old[:80]!r}"
    src = src.replace(old, new)

# ---------- блок 27: helpers P1 ----------
HELPERS = '''# ---------- block 27: P1 helpers (этап 3) ----------
def _git_version_ok(ver):
    m = re.search(r"git version (\\d+)\\.(\\d+)", ver or "")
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
        append(path, line + "\\n")
        after = read(path).splitlines()
        if line in after and all(b in after for b in before):
            return True
    return False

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

'''
rep("# ---------- block 2: depend / cascade ----------\n", HELPERS + "# ---------- block 2: depend / cascade ----------\n")

# ---------- P1-12: кэш дрейфа по содержимому карточек ----------
rep('''def _index_sig():
    p = os.path.join(FIX, "INDEX.tsv")
    if not os.path.isfile(p): return ""
    st = os.stat(p)
    return f"{st.st_size}:{int(st.st_mtime)}"''',
'''def _index_sig():
    p = os.path.join(FIX, "INDEX.tsv")
    sig = ""
    if os.path.isfile(p):
        st = os.stat(p); sig = f"{st.st_size}:{int(st.st_mtime)}"
    cd = os.path.join(FIX, "cards"); csig = []
    if os.path.isdir(cd):
        for f in sorted(os.listdir(cd)):
            if f.endswith(".md"):
                st = os.stat(os.path.join(cd, f)); csig.append(f"{f}:{st.st_size}:{int(st.st_mtime)}")
    return sig + "|" + ",".join(csig)''')

# ---------- P1-13: slice ready против замороженных веток ----------
rep('''    ready = [t["id"] for t in tasks if t.get("status") == "ready"]
    park = {b: v["reason"] for b, v in park_state().items() if v["status"] == "park"}''',
'''    park = {b: v["reason"] for b, v in park_state().items() if v["status"] == "park"}
    ready = [t["id"] for t in tasks if t.get("status") == "ready" and t.get("branch", t["id"]) not in park]''')

# ---------- P1-22: fresh_trace по своей задаче + продление аренды ----------
rep('''def fresh_trace(owner):
    """22.2: search fresh owner trace by file tails, not full reads."""
    cutoff = 60.0
    td = tasks_dir()
    if os.path.isdir(td):
        for f in os.listdir(td):
            if not f.endswith(".tsv"): continue
            p = os.path.join(td, f)
            if (time.time() - os.path.getmtime(p)) > cutoff * 60: continue''',
'''def fresh_trace(owner, task=None):
    """22.2 / P1-22: свежий след владельца по СВОЕЙ задаче (не по всем), хвосты файлов."""
    cutoff = 60.0
    td = tasks_dir()
    if os.path.isdir(td):
        files = [task + ".tsv"] if task else [f for f in os.listdir(td) if f.endswith(".tsv")]
        for f in files:
            p = os.path.join(td, f)
            if not os.path.isfile(p): continue
            if (time.time() - os.path.getmtime(p)) > cutoff * 60: continue''')
rep('''def lock_live(m):
    return age_min(m.get("born_at","")) <= 60 or fresh_trace(m.get("owner",""))''',
'''def lock_live(m):
    return age_min(m.get("born_at","")) <= 60 or fresh_trace(m.get("owner",""), m.get("task") or None)''')

# ---------- P1-14: lint IndexError ----------
rep('                    own_data = rows.get(cid, [""] * 7)[6] if cid in rows else ""',
    '                    _rc = rows.get(cid, []); own_data = _rc[6] if len(_rc) > 6 else ""')

# ---------- P1-16: lint LaTeX/заголовки/формулы/Самопроверка ----------
rep('''            if "сокращение" in txt.lower() and not re.search(r"^кратность:", txt, re.M | re.I):
                defects.append(f"сокращение поиска без оценки кратности в {cid}")''',
'''            if "сокращение" in txt.lower() and not re.search(r"^кратность:", txt, re.M | re.I):
                defects.append(f"сокращение поиска без оценки кратности в {cid}")
            # P1-16: LaTeX, заголовки глубже 3, индексные формулы, Самопроверка
            if re.search(r"\\$[^$]+\\$|\\\\\\(|\\\\\\[|\\\\frac|\\\\sum|\\\\int|\\\\begin\\{", txt):
                defects.append(f"LaTeX в {cid}")
            if re.search(r"^#{4,}\\s", txt, re.M):
                defects.append(f"заголовок глубже 3 в {cid}")
            if re.search(r"[_^]\\{", txt):
                defects.append(f"индексная формула в {cid}")
            if truth in ("prf", "emp") and cid in rows and len(rows[cid]) > 6 and rows[cid][6]:
                dp = os.path.join(ROOT, rows[cid][6])
                if os.path.isfile(dp) and not re.search(r"самопроверка", txt, re.I):
                    defects.append(f"нет раздела Самопроверка в {cid}")''')
rep('''    # block 0: Word/docx forbidden
    for base, _, fs in os.walk(FIX):''',
'''    # P1-16: протухший INDEX.md и циклы DEPEND
    imd = os.path.join(FIX, "INDEX.md")
    if os.path.isfile(imd) and os.path.isfile(ip) and os.path.getmtime(imd) < os.path.getmtime(ip):
        defects.append("INDEX.md протух (старее INDEX.tsv) — перегенерируй index md")
    cyc = _dep_cycles(dep)
    if cyc: defects.append("цикл DEPEND: " + ",".join(cyc))
    # block 0: Word/docx forbidden
    for base, _, fs in os.walk(FIX):''')

# ---------- P1-15: index append 12 колонок + точная строка + повтор x3 ----------
rep('''        if len(cells) < 3: print("1 строка INDEX: минимум id истина новизна"); return 1''',
'''        if len(cells) != 12: print("1 строка INDEX: ровно 12 колонок"); return 1''')
rep('''        append(ip, row.rstrip("\\n") + "\\n")
        if row.split("\\t")[0] not in read(ip): print("1 обратное чтение не подтвердило"); return 1
        print("200 строка INDEX добавлена"); return 0''',
'''        if not _append_shared(ip, row.rstrip("\\n")):
            print("1 обратное чтение не подтвердило (3 попытки)"); return 1
        print("200 строка INDEX добавлена"); return 0''')

# ---------- P1-17: flow видит GOTO/NEXT внутри IF ----------
rep('''        adj = {i: [i + 1] for i in range(len(lines))}
        for i, s in enumerate(lines):
            m = re.match(r"GOTO (\\w+)", s)
            if m:
                if m.group(1) not in labels: bad.append(f"{rel}: GOTO {m.group(1)} без метки")
                else: adj[i] = [labels[m.group(1)]]''',
'''        adj = {i: [i + 1] for i in range(len(lines))}
        for i, s in enumerate(lines):
            m = re.search(r"\\bGOTO (\\w+)", s)
            if m:
                if m.group(1) not in labels: bad.append(f"{rel}: GOTO {m.group(1)} без метки")
                else: adj[i] = [labels[m.group(1)]] if s.startswith("GOTO") else [i + 1, labels[m.group(1)]]
            # NEXT (в т.ч. внутри IF) — fall-through к следующему кандидату, учтён adj[i]=[i+1]''')
rep('''        for i, s in enumerate(lines):
            m = re.match(r"GOTO (\\w+)", s)
            if m and m.group(1) in labels and labels[m.group(1)] < i:''',
'''        for i, s in enumerate(lines):
            m = re.search(r"\\bGOTO (\\w+)", s)
            if m and m.group(1) in labels and labels[m.group(1)] < i:''')

# ---------- P1-18: task new cost>0, потолок не выше жёсткого максимума ----------
rep('''        if not a.cost: print("1 задача без оценки стоимости не создаётся"); return 1
        ceiling = float(a.ceiling or 1e7)
        if float(a.cost) > ceiling:
            print(f"1 отклонено: оценка {a.cost} выше потолка {ceiling:.0e}, требуется декомпозиция"); return 1''',
'''        try: cost_v = float(a.cost)
        except Exception: cost_v = -1
        if cost_v <= 0: print("1 задача без положительной оценки стоимости не создаётся"); return 1
        ceiling = float(a.ceiling) if a.ceiling else CEILINGS["ops"]
        if ceiling > CEILINGS["ops_hard_max"]: print("1 потолок выше жёсткого максимума операций"); return 1
        if cost_v > ceiling:
            print(f"1 отклонено: оценка {a.cost} выше потолка {ceiling:.0e}, требуется декомпозиция"); return 1''')
rep('        if card and float(a.cost) > CEILINGS["cheap"]:', '        if card and cost_v > CEILINGS["cheap"]:')

# ---------- P1-19: report состояние/вердикт обязательны, причина <=10, exact с источником ----------
rep('''def cmd_report(a):
    read_t = 0''',
'''def cmd_report(a):
    if not a.state or a.state not in ("ЗЕЛЕНО", "КРАСНО"):
        print("1 СОСТОЯНИЕ обязательно: ЗЕЛЕНО|КРАСНО"); return 1
    if not a.verdict or a.verdict not in ("ПУБЛИКОВАТЬ", "НЕ ПУБЛИКОВАТЬ"):
        print("1 ВЕРДИКТ обязателен: ПУБЛИКОВАТЬ|НЕ ПУБЛИКОВАТЬ"); return 1
    reason = a.reason or "этап завершён"
    if len(reason.split()) > 10: print("1 причина вердикта больше 10 слов"); return 1
    if a.exact and not getattr(a, "source", None): print("1 точный расход требует источника (--source)"); return 1
    read_t = 0''')
rep('    expense = f"расход токенов: {a.exact}" if a.exact else f"расход токенов: {read_t} (оценка)"',
    '    expense = f"расход токенов: {a.exact} (источник: {a.source})" if a.exact else f"расход токенов: {read_t} (оценка)"')
rep('''    lines.append(f"СОСТОЯНИЕ: {a.state or 'ЗЕЛЕНО'}")
    lines.append(f"ВЕРДИКТ: {a.verdict or 'ПУБЛИКОВАТЬ'} — {a.reason or 'этап завершён'}")''',
'''    lines.append(f"СОСТОЯНИЕ: {a.state}")
    lines.append(f"ВЕРДИКТ: {a.verdict} — {reason}")''')
rep('''        {"role": a.role, "owner": a.owner, "task": a.task or "", "state": a.state or "ЗЕЛЕНО",
         "verdict": a.verdict or "ПУБЛИКОВАТЬ", "reason": a.reason or "", "at": now()}, ensure_ascii=False))
    print("\\n".join(lines)); return 0''',
'''        {"role": a.role, "owner": a.owner, "task": a.task or "", "state": a.state,
         "verdict": a.verdict, "reason": reason, "at": now()}, ensure_ascii=False))
    _renew_lease(a.owner, a.task)
    print("\\n".join(lines)); return 0''')

# ---------- P1-20: предметный бюджет не выше входа 18000 ----------
rep('''    if mult == "max": return CEILINGS["window_tokens"] - CEILINGS["reserve_tokens"]
    try: return int(base * float(str(mult).lstrip("x")))
    except Exception: return base''',
'''    cap = LIMITS["input"]
    if mult == "max": return min(CEILINGS["window_tokens"] - CEILINGS["reserve_tokens"], cap)
    try: return min(int(base * float(str(mult).lstrip("x"))), cap)
    except Exception: return min(base, cap)''')

# ---------- P1-21: branch returned в наборе + возврат из open/returned ----------
rep('''        if status not in ("open", "done", "park", "ref", "ann"):
            print("1 статус open|done|park|ref|ann"); return 1''',
'''        if status not in ("open", "done", "park", "ref", "ann", "returned"):
            print("1 статус open|done|park|ref|ann|returned"); return 1''')
rep('''        if a.point not in br: print("1 нет точки " + a.point); return 1
        v = br[a.point]
        kids = [w for w in br.values() if w["parent"] == a.point]''',
'''        if a.point not in br: print("1 нет точки " + a.point); return 1
        v = br[a.point]
        if v["status"] not in ("open", "returned"): print("1 возврат только из open/returned"); return 1
        kids = [w for w in br.values() if w["parent"] == a.point]''')

# ---------- P1-22: продление аренды в task status ----------
rep('''        append(os.path.join(tasks_dir(), a.id + ".tsv"), f"{now()}\\t{a.owner}\\t{a.status}\\t{a.note or ''}\\n")
        print("200 статус записан"); return 0''',
'''        append(os.path.join(tasks_dir(), a.id + ".tsv"), f"{now()}\\t{a.owner}\\t{a.status}\\t{a.note or ''}\\n")
        _renew_lease(a.owner, a.id)
        print("200 статус записан"); return 0''')

# ---------- P1-23: guard читает удалённые замки; release не-dict отказ ----------
rep('''def guard_check(role, owner, paths, intent="write", task=None, content_file=None):''',
'''def guard_check(role, owner, paths, intent="write", task=None, content_file=None, api=None):''')
rep('''    held_lock = next((m for m in read_locks() if m.get("role") == role and m.get("owner") == owner), None)''',
'''    _locks, _ = locks_any(api or "local")
    held_lock = next((m for m in _locks if m.get("role") == role and m.get("owner") == owner), None)''')
rep('''    rc, msg = guard_check(role, owner, paths, intent, task or getattr(a, "task", None), getattr(a, "content_file", None))''',
'''    rc, msg = guard_check(role, owner, paths, intent, task or getattr(a, "task", None), getattr(a, "content_file", None), getattr(a, "api", None))''')
rep('''    rc, msg = guard_check(a.role, a.owner, paths, a.intent, getattr(a, "task", None), getattr(a, "content_file", None))''',
'''    rc, msg = guard_check(a.role, a.owner, paths, a.intent, getattr(a, "task", None), getattr(a, "content_file", None), getattr(a, "api", None))''')
rep('''        st, old, sha = gh_get_file(rel)
        if st == 0: print("0 сеть API недоступна"); return 2
        if st == 200 and isinstance(old, dict):
            if old.get("owner") != a.owner:
                if not a.stale: print("403 чужой живой замок не снимать"); return 1
                if age_min(old.get("born_at", "")) <= 60 or fresh_trace(old.get("owner", "")):
                    print("403 замок жив, не брошен"); return 1
                append(os.path.join(BOT, "a2a", "inbox.jsonl"), json.dumps(
                    {"from": "system", "to": old.get("owner", ""), "kind": "stale_release",
                     "text": f"замок снят {a.owner}", "at": now()}, ensure_ascii=False) + "\\n")
            dst, _ = gh("DELETE", rel, {"message": f"release {a.role} {a.owner}", "sha": sha})
            if dst not in (200, 404): print(f"{dst} ошибка DELETE"); return 1
        if os.path.isfile(lp): os.remove(lp)  # mirror follows remote truth
        print("200 освобождён"); return 0''',
'''        st, old, sha = gh_get_file(rel)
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
                 "text": f"замок снят {a.owner}", "at": now()}, ensure_ascii=False) + "\\n")
        dst, _ = gh("DELETE", rel, {"message": f"release {a.role} {a.owner}", "sha": sha})
        if dst not in (200, 404): print(f"{dst} ошибка DELETE"); return 1
        if os.path.isfile(lp): os.remove(lp)  # mirror follows remote truth
        print("200 освобождён"); return 0''')

# ---------- P1-24: токен не в argv (GIT_CONFIG env) ----------
rep('''    tok = os.environ.get("QWR_TOKEN")
    pre = ["git"]
    if tok and getattr(a, "api", "local") == "github":
        auth = "Authorization: Basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
        pre = ["git", "-c", f"http.extraheader={auth}"]
    def git(*args):
        return subprocess.run(pre + list(args), cwd=ROOT, capture_output=True, text=True)''',
'''    tok = os.environ.get("QWR_TOKEN")
    genv = dict(os.environ)
    if tok and getattr(a, "api", "local") == "github":
        auth = "Authorization: Basic " + base64.b64encode(f"x-access-token:{tok}".encode()).decode()
        genv["GIT_CONFIG_COUNT"] = "1"; genv["GIT_CONFIG_KEY_0"] = "http.extraheader"; genv["GIT_CONFIG_VALUE_0"] = auth
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, env=genv)''')

# ---------- P1-25: исключение файлов без первого коммита ----------
rep('        git("reset", "-q", "HEAD", "--", f)', '        git("rm", "--cached", "-q", "--force", "--", f)')

# ---------- P1-26: selftest SKIP на git<2.28 ----------
rep('''    has_git = shutil.which("git") is not None
    if has_git:
        def g(*args): subprocess.run(["git", *args], cwd=dst, capture_output=True, text=True)''',
'''    has_git = shutil.which("git") is not None
    git_ok, git_reason = _git_supports_b() if has_git else (False, "git отсутствует")
    if has_git and git_ok:
        def g(*args): subprocess.run(["git", *args], cwd=dst, capture_output=True, text=True)''')
rep('''        ck("A слияние в main fast-forward без force", True, "SKIP: git отсутствует", skip=True)
        ck("8.11 секрет в диффе блокирует пуш", True, "SKIP: git отсутствует", skip=True)
        ck("22.5 монолит не коммитится (.gitignore)", True, "SKIP: git отсутствует", skip=True)''',
'''        ck("A слияние в main fast-forward без force", True, f"SKIP: {git_reason}", skip=True)
        ck("8.11 секрет в диффе блокирует пуш", True, f"SKIP: {git_reason}", skip=True)
        ck("22.5 монолит не коммитится (.gitignore)", True, f"SKIP: {git_reason}", skip=True)''')

# ---------- P1-27: load_dicts только предметный слой %s ----------
rep('''def load_dicts():
    d = {}
    for name, letter in [("common","c"),("group","g"),("role","r")]:
        p = os.path.join(BOT, "dict", name + ".kv")
        if os.path.isfile(p):
            for line in read(p).splitlines():
                line = line.strip()
                if not line or line.startswith("#"): continue
                code, _, key = line.partition(" ")
                d[code] = key
    tp = os.path.join(FIX, "TERMS.md")''',
'''def load_dicts():
    d = {}
    # P1-27: слои %c/%g/%r удалены; единственный словарь — предметный %s (TERMS.md)
    tp = os.path.join(FIX, "TERMS.md")''')
rep('        codes = set(re.findall(r"%[cgrs]\\d+", txt))', '        codes = set(re.findall(r"%[a-z]\\d+", txt))')
rep('            if re.search(r"%[cgrs]\\d+", txt): defects.append(f"плейсхолдер кода в {cid}")',
    '            if re.search(r"%[a-z]\\d+", txt): defects.append(f"плейсхолдер кода в {cid}")')

# ---------- CLI: report --source, guard --api ----------
rep('''    rp.add_argument("--state"); rp.add_argument("--verdict"); rp.add_argument("--reason")''',
'''    rp.add_argument("--state"); rp.add_argument("--verdict"); rp.add_argument("--reason"); rp.add_argument("--source")''')
rep('''    g.add_argument("--content-file"); g.add_argument("--task")''',
'''    g.add_argument("--content-file"); g.add_argument("--task"); g.add_argument("--api", choices=["local","github"], default=None)''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("STAGE3 CODE OK:", len(src.encode()), "bytes")
