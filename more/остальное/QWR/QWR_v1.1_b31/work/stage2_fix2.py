# -*- coding: utf-8 -*-
import ast, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RD = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "roles")
# PLN: убрать blanket deny data/* (create_only whitelist остаётся ограничителем)
p = os.path.join(RD, "PLN.txt"); t = open(p, encoding="utf-8").read()
assert ",fixrealm/data/*" in t
t = t.replace(",fixrealm/data/*", "")
open(p, "w", encoding="utf-8").write(t); print("PLN deny: data/* снят")
# AUD: убрать deny INDEX.tsv (каскад AUD аппендит INDEX)
p = os.path.join(RD, "AUD.txt"); t = open(p, encoding="utf-8").read()
assert ",fixrealm/INDEX.tsv" in t
t = t.replace(",fixrealm/INDEX.tsv", "")
open(p, "w", encoding="utf-8").write(t); print("AUD deny: INDEX.tsv снят")

# s_eur: задача остаётся ready (open_q даёт opn-карточка), статус open не ставим
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
old = '''        run(d2, "release", "--role", "PLN", "--owner", "x")
        run(d2, "claim", "--role", "WRK", "--owner", "x", "--task", "T9031")
        run(d2, "task", "status", "--id", "T9031", "--owner", "x", "--status", "open", "--role", "WRK")
        run(d2, "release", "--role", "WRK", "--owner", "x", "--task", "T9031")'''
new = '''        run(d2, "release", "--role", "PLN", "--owner", "x")'''
assert src.count(old) == 1
src = src.replace(old, new)
ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("s_eur fixed:", len(src.encode()))
