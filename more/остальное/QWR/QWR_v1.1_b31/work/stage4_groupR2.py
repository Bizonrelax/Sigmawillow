# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# P2-29 блок 17.12: проверка «дефицит без списка файлов» должна быть достижима (до расчёта дефицита)
rep('            if deficit <= 0: print("ОТКАЗ: дефицита нет"); return 1\n            if not files: print("ОТКАЗ: дефицит без списка файлов основанием не является"); return 1',
    '            if not files: print("ОТКАЗ: дефицит без списка файлов основанием не является"); return 1\n            if deficit <= 0: print("ОТКАЗ: дефицита нет"); return 1')

P29 = r'''    # P2-29 честные golden блоков 0/20/21/6/17.12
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
    w(r6, "qwr/bot/a2a/locks/PLN.json", json.dumps({"epoch": 5, "owner": "old", "task": "", "born": old, "ver": composite_ver()}))
    run(r6, "claim", "--role", "PLN", "--owner", "new", "--take-stale")
    try: ep = json.loads(rd(r6, "qwr/bot/a2a/locks/PLN.json")).get("epoch")
    except Exception: ep = None
    ck("P2-29 блок6: локальный захват брошенного → эпоха+1", ep == 6, f"epoch={ep}")
    run(rr, "task", "new", "--id", "T9998", "--role", "PLN", "--owner", "pa", "--block", "A9800-A9810",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9800")
    rc, out = run(rr, "ceiling", "auto", "--task", "T9998", "--trigger", "deficit", "--role", "PLN", "--owner", "pa")
    ck("P2-29 блок17.12: дефицит без списка файлов отклонён", rc == 1 and "без списка файлов" in out, out[:80])
'''
rep("    # P2-34 золотой переиспользования через месяц", P29 + "    # P2-34 золотой переиспользования через месяц")

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("group R2 (P2-29) OK:", len(src.encode()))
