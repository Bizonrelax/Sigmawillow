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
