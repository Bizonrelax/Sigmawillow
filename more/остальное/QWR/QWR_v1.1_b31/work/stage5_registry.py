# -*- coding: utf-8 -*-
"""Этап 5: реестр частей монолита (vol log + ТДВ), хук точного счётчика токенов, группа S."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# 1) need_arg: log требует --file
rep('    need_arg = {"check": "file", "join": "dir", "renumber": "dir"}.get(a.sub)',
    '    need_arg = {"check": "file", "join": "dir", "renumber": "dir", "log": "file"}.get(a.sub)')

# 2) ветка log в cmd_vol (перед return 2)
LOG_BRANCH = '''    if a.sub == "log":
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
        write(rp, json.dumps(reg, ensure_ascii=False, indent=1) + "\\n")
        res = "ОТКАЗ" if errs else "OK"
        print(f"ТДВ — реестр частей монолита. Вставь/замени запись части {num} (проверка {res}):")
        print("")
        print(f"| {num} | {e['created_at']} | {e['last_checked_at']} | {e['check_count']} | {e['last_modified_at']} | {ns} | {sha} |")
        print("")
        print(f"<!-- часть {num} из {info.get('N') if info else '?'}, sha256={sha}, проверка={res} -->")
        if errs:
            for x in errs[:3]: print("<!-- дефект: " + x + " -->")
        return 1 if errs else 0
'''
rep('    if a.sub == "diff": return _vol_diff(a)\n    return 2\n',
    '    if a.sub == "diff": return _vol_diff(a)\n' + LOG_BRANCH + '    return 2\n')

# 3) CLI: vol choices +log, аргументы --ns/--note
rep('    vl = sub.add_parser("vol"); vl.add_argument("sub", choices=["pack","check","join","renumber","diff"])',
    '    vl = sub.add_parser("vol"); vl.add_argument("sub", choices=["pack","check","join","renumber","diff","log"])')
rep('    for x in ["--max-bytes","--target","--out","--file","--dir","--old","--new"]: vl.add_argument(x)',
    '    for x in ["--max-bytes","--target","--out","--file","--dir","--old","--new","--ns","--note"]: vl.add_argument(x)')

# 4) хук точного счётчика токенов (офлайн — прежняя оценка)
rep('''def cmd_tokens(a):
    if a.sub == "est":
        total = 0
        for p in a.files:
            fp = p if os.path.isabs(p) else os.path.join(ROOT, p)
            t = est_file(fp); total += t
            print(f"{p}\\t{t}")
        print(f"ИТОГО\\t{total}\\t(оценка qwr-bytes/1)")
        return 0
    return 2''',
    '''def cmd_tokens(a):
    if a.sub == "est":
        try:
            import tiktoken; enc = tiktoken.get_encoding("cl100k_base")
        except Exception:
            enc = None
        total = 0
        for p in a.files:
            fp = p if os.path.isabs(p) else os.path.join(ROOT, p)
            t = len(enc.encode(read(fp))) if enc else est_file(fp); total += t
            print(f"{p}\\t{t}")
        tag = "(точно tiktoken)" if enc else "(оценка qwr-bytes/1)"
        print(f"ИТОГО\\t{total}\\t{tag}")
        return 0
    return 2''')

# 5) контракт паспорта: vol log
rep('    "vol pack/check/join/renumber/diff — части монолита (блок 25)",',
    '    "vol pack/check/join/renumber/diff/log — части; log — реестр частей, ТДВ (блок 25)",')

# 6) группа S: регрессия реестра и счётчика
GROUP_S = r'''def _st_group_S(C):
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

'''
rep("def cmd_selftest(a):\n", GROUP_S + "def cmd_selftest(a):\n")
rep("    _st_group_P(C)\n    _st_group_Q(C)\n    _st_group_R(C)\n    _st_group_V(C)\n",
    "    _st_group_P(C)\n    _st_group_Q(C)\n    _st_group_R(C)\n    _st_group_V(C)\n    _st_group_S(C)\n")

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("stage5 registry OK:", len(src.encode()))
