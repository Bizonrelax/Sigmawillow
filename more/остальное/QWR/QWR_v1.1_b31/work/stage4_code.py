# -*- coding: utf-8 -*-
"""Этап 4 — P2-30/32/33/36. Патч кода qwr.py. Запускать на копии baseline b29."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f"ожидал {n}, нашёл {c}: {old[:80]!r}"
    src = src.replace(old, new)

# ---------- helpers: регенерация (P2-32) + ledger (P2-30) ----------
HELPERS = '''def _regen_index_md():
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
    print(read(p).rstrip("\\n")); return 0

'''
rep("def _dep_cycles(dep):", HELPERS + "def _dep_cycles(dep):")

# ---------- P2-32: регенерация после мутаций ----------
rep('        if not _append_shared(ip, row.rstrip("\\n")):\n            print("1 обратное чтение не подтвердило (3 попытки)"); return 1\n        print("200 строка INDEX добавлена"); return 0',
    '        if not _append_shared(ip, row.rstrip("\\n")):\n            print("1 обратное чтение не подтвердило (3 попытки)"); return 1\n        _regen_index_md()\n        print("200 строка INDEX добавлена"); return 0')
rep('        print(f"200 каскад ref: ann у {\', \'.join(ann) or \'нет\'}; заключение CASCADE-{n}")',
    '        _regen_index_md()\n        print(f"200 каскад ref: ann у {\', \'.join(ann) or \'нет\'}; заключение CASCADE-{n}")')
rep('        print(f"200 каскад prf: abs у {\', \'.join(promoted) or \'нет\'}; статус истины пересматривает владелец номера")',
    '        _regen_index_md()\n        print(f"200 каскад prf: abs у {\', \'.join(promoted) or \'нет\'}; статус истины пересматривает владелец номера")')
rep('        print(f"200 {key}={a.value} записан в ceiling.tsv")',
    '        _regen_ceiling_md()\n        print(f"200 {key}={a.value} записан в ceiling.tsv")')
rep('        print(f"АВТОПОТОЛОК: {key} {cur_s}->{new_s} ветка {branch} триггер {trigger} CEIL-{n}")',
    '        _regen_ceiling_md()\n        print(f"АВТОПОТОЛОК: {key} {cur_s}->{new_s} ветка {branch} триггер {trigger} CEIL-{n}")')
rep('        print(f"200 факт записан CEIL-{n}: расход {a.spent}, сдвиг {a.shift}")',
    '        _regen_ceiling_md()\n        print(f"200 факт записан CEIL-{n}: расход {a.spent}, сдвиг {a.shift}")')

# ---------- P2-33: «сирота» -> «неполнота» (карточки/data) ----------
rep('        if not cp or not os.path.isfile(cp): defects.append(f"карточка не существует {i}: {card}")',
    '        if not cp or not os.path.isfile(cp): defects.append(f"неполнота: карточка не существует {i}: {card}")')
rep('        if data and not os.path.isfile(os.path.join(ROOT, data)): defects.append(f"data не существует {i}: {data}")',
    '        if data and not os.path.isfile(os.path.join(ROOT, data)): defects.append(f"неполнота: data не существует {i}: {data}")')
rep('            if not has_data and not has_proof: defects.append(f"{truth} без data и доказательства {i}")',
    '            if not has_data and not has_proof: defects.append(f"неполнота: {truth} без data и доказательства {i}")')
rep('        if cid not in rows: defects.append(f"карточка без строки INDEX {cid}")',
    '        if cid not in rows: defects.append(f"неполнота: карточка без строки INDEX {cid}")')
rep('    rc, out = run(dst, "lint"); ck("A lint ловит плейсхолдер и сироту", rc == 1 and "плейсхолдер" in out, out)',
    '    rc, out = run(dst, "lint"); ck("A lint ловит плейсхолдер и неполноту", rc == 1 and "плейсхолдер" in out, out)')

# ---------- P2-30: читатели ----------
# inbox read
rep('''def cmd_inbox(a):
    rc = _guard_write(a, ["qwr/bot/a2a/inbox.jsonl"], "append")
    if rc: return rc
    msg = {"from":a.owner,"to":a.to,"kind":a.kind,"text":a.text,"at":now()}
    append(os.path.join(BOT,"a2a","inbox.jsonl"), json.dumps(msg, ensure_ascii=False)+"\\n")
    print("200 сообщение"); return 0''',
'''def cmd_inbox(a):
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
            print(f"{m.get('at','')}\\t{m.get('from','')}->{m.get('to','')}\\t{m.get('kind','')}\\t{m.get('text','')}")
        if not msgs: print("inbox пуст")
        return 0
    if not (getattr(a, "frm", None) and a.to and a.kind and a.text):
        print("1 inbox send: нужны --from --to --kind --text"); return 1
    rc = _guard_write(a, ["qwr/bot/a2a/inbox.jsonl"], "append")
    if rc: return rc
    msg = {"from":a.owner,"to":a.to,"kind":a.kind,"text":a.text,"at":now()}
    append(os.path.join(BOT,"a2a","inbox.jsonl"), json.dumps(msg, ensure_ascii=False)+"\\n")
    print("200 сообщение"); return 0''')
# birth list
rep('''def cmd_birth(a):
    bp = os.path.join(BOT, "a2a", "births", f'{now().replace(":","").replace("-","")}-{a.owner}.json')''',
'''def cmd_birth(a):
    if getattr(a, "sub", "record") == "list":
        bd = os.path.join(BOT, "a2a", "births"); out = []
        if os.path.isdir(bd):
            for f in sorted(os.listdir(bd)):
                if not f.endswith(".json"): continue
                try: r = json.loads(read(os.path.join(bd, f)))
                except Exception: continue
                out.append(f"{r.get('born_at','')}\\t{r.get('owner','')}\\t{r.get('role','')}\\t{r.get('task','')}\\t{r.get('ver','')}")
        print("\\n".join(out) if out else "рождений нет"); return 0
    if not (a.owner and a.role): print("1 birth record: нужны --owner --role"); return 1
    bp = os.path.join(BOT, "a2a", "births", f'{now().replace(":","").replace("-","")}-{a.owner}.json')''')
# task list
rep('''        meta["status"] = task_status(a.id)
        print(json.dumps(meta, ensure_ascii=False)); return 0
    return 2''',
'''        meta["status"] = task_status(a.id)
        print(json.dumps(meta, ensure_ascii=False)); return 0
    if a.sub == "list":
        ts = all_tasks()
        for m in ts: print(json.dumps(m, ensure_ascii=False))
        if not ts: print("задач нет")
        return 0
    return 2''')
# branch get
rep('''        print(f"200 park {a.point} с запиской: {a.reason or 'исчерпано'}")
        return 0
    return 2''',
'''        print(f"200 park {a.point} с запиской: {a.reason or 'исчерпано'}")
        return 0
    if a.sub == "get":
        if a.point not in br: print("1 нет точки " + a.point); return 1
        print(json.dumps(br[a.point], ensure_ascii=False)); return 0
    return 2''')
# depend get
rep('''        print("\\n".join(out) if out else "DEPEND пуст: все карточки abs")
        return 0
    return 2''',
'''        print("\\n".join(out) if out else "DEPEND пуст: все карточки abs")
        return 0
    if a.sub == "get":
        if a.id not in dep: print("1 нет опоры " + a.id); return 1
        print(json.dumps(dep[a.id], ensure_ascii=False)); return 0
    return 2''')

# ---------- P2-36: quiet doctor/selftest ----------
rep('''    allok = True
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}\\t{name}\\t{detail}")
        allok = allok and ok
    if getattr(a, "measure", False):''',
'''    allok = True
    quiet = getattr(a, "quiet", False)
    for name, ok, detail in checks:
        if not quiet: print(f"{'PASS' if ok else 'FAIL'}\\t{name}\\t{detail}")
        allok = allok and ok
    if getattr(a, "measure", False) and not quiet:''')
rep('''    allok = True
    for name, ok, detail, skip in results:
        tag = "SKIP" if skip else ("PASS" if ok else "FAIL")
        print(f"{tag}\\t{name}\\t{detail}")
        allok = allok and (ok or skip)
    print("SELFTEST " + ("OK" if allok else "FAIL"))
    return 0 if allok else 1''',
'''    allok = True
    quiet = getattr(a, "quiet", False)
    npass = nfail = nskip = 0
    for name, ok, detail, skip in results:
        tag = "SKIP" if skip else ("PASS" if ok else "FAIL")
        if skip: nskip += 1
        elif ok: npass += 1
        else: nfail += 1
        if not quiet or tag == "FAIL": print(f"{tag}\\t{name}\\t{detail}")
        allok = allok and (ok or skip)
    print(f"SELFTEST {'OK' if allok else 'FAIL'}: {npass} PASS, {nfail} FAIL, {nskip} SKIP")
    return 0 if allok else 1''')

# ---------- CLI ----------
rep('    dp = sub.add_parser("depend"); dp.add_argument("sub", choices=["add","list"])',
    '    dp = sub.add_parser("depend"); dp.add_argument("sub", choices=["add","list","get"])')
rep('    brp = sub.add_parser("branch"); brp.add_argument("sub", choices=["new","list","return","exhaust"])',
    '    brp = sub.add_parser("branch"); brp.add_argument("sub", choices=["new","list","return","exhaust","get"])')
rep('    tk = sub.add_parser("task"); tk.add_argument("sub", choices=["new","status","get"])',
    '    tk = sub.add_parser("task"); tk.add_argument("sub", choices=["new","status","get","list"])')
rep('''    b = sub.add_parser("birth"); b.add_argument("--owner", required=True); b.add_argument("--role", required=True); b.add_argument("--task")''',
'''    b = sub.add_parser("birth"); b.add_argument("sub", nargs="?", choices=["record","list"], default="record")
    b.add_argument("--owner"); b.add_argument("--role"); b.add_argument("--task")''')
rep('''    ib = sub.add_parser("inbox"); ib.add_argument("--from", dest="frm", required=True); ib.add_argument("--to", required=True)
    ib.add_argument("--kind", required=True); ib.add_argument("--text", required=True)
    ib.add_argument("--role"); ib.add_argument("--owner")''',
'''    ib = sub.add_parser("inbox"); ib.add_argument("sub", nargs="?", choices=["send","read"], default="send")
    ib.add_argument("--from", dest="frm"); ib.add_argument("--to")
    ib.add_argument("--kind"); ib.add_argument("--text")
    ib.add_argument("--role"); ib.add_argument("--owner")
    lg = sub.add_parser("ledger"); lg.add_argument("sub", nargs="?", choices=["show"], default="show")''')
rep('    dr = sub.add_parser("doctor"); dr.add_argument("--measure", action="store_true")',
    '    dr = sub.add_parser("doctor"); dr.add_argument("--measure", action="store_true"); dr.add_argument("--quiet", action="store_true")')
rep('    sub.add_parser("selftest")',
    '    stq = sub.add_parser("selftest"); stq.add_argument("--quiet", action="store_true")')
rep('"cost":cmd_cost}[a.cmd]', '"cost":cmd_cost,"ledger":cmd_ledger}[a.cmd]')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("STAGE4 CODE OK:", len(src.encode()), "bytes")
