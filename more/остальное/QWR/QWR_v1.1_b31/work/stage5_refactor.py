# -*- coding: utf-8 -*-
"""Вынос крупных самодостаточных групп selftest (P/Q/R/V) в top-level def.
Поведение не меняется: тела переносятся дословно, хелперы передаются через контекст C."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()

mP = "    # --- group P: P0 regression (этап 2) — негативные тесты, обязанные падать на b27 ---\n"
mQ = "    # --- group Q: P1 regression (этап 3) ---\n"
mR = "    # --- group R: P2 regression (этап 4) ---\n"
mV = "    # --- group V: vol — части монолита (блок 25, этап 1) ---\n"
mEnd = '    allok = True\n    quiet = getattr(a, "quiet", False)\n    npass = nfail = nskip = 0\n'
for m in (mP, mQ, mR, mV, mEnd):
    assert src.count(m) == 1, f"marker not unique: {m[:60]!r} count={src.count(m)}"
iP, iQ, iR, iV, iEnd = (src.index(m) for m in (mP, mQ, mR, mV, mEnd))
assert iP < iQ < iR < iV < iEnd
parts = {"P": src[iP:iQ], "Q": src[iQ:iR], "R": src[iR:iV], "V": src[iV:iEnd]}

UNPACK = ("    ck = C.ck; mkcard = C.mkcard; mkrepo = C.mkrepo; rd = C.rd; run = C.run\n"
          "    w = C.w; tmp = C.tmp; mkdep = C.mkdep; mkenv = C.mkenv\n")
funcs = []
for g in ("P", "Q", "R", "V"):
    funcs.append(f"def _st_group_{g}(C):\n" + UNPACK + parts[g] + "\n")
funcs_block = "\n".join(funcs) + "\n"

calls = ('    C = argparse.Namespace(ck=ck, mkcard=mkcard, mkrepo=mkrepo, rd=rd, run=run,\n'
         '                           w=w, tmp=tmp, mkdep=mkdep, mkenv=mkenv)\n'
         '    _st_group_P(C)\n    _st_group_Q(C)\n    _st_group_R(C)\n    _st_group_V(C)\n')
# replace the four group bodies with calls
src = src[:iP] + calls + src[iEnd:]
# insert top-level group functions right before cmd_selftest
anchor = "def cmd_selftest(a):\n"
assert src.count(anchor) == 1
src = src.replace(anchor, funcs_block + anchor)

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
# report new cmd_selftest size
import re
m = re.search(r"\ndef cmd_selftest\(a\):\n.*?\n(?=# ---------- publish)", src, re.S)
print("refactor OK; qwr.py bytes:", len(src.encode()))
print("cmd_selftest body bytes:", len(m.group(0).encode()) if m else "?")
for g in ("P","Q","R","V"):
    mm = re.search(rf"\ndef _st_group_{g}\(C\):\n.*?\n(?=\ndef |\n# ----------)", src, re.S)
    print(f"_st_group_{g} bytes:", len(mm.group(0).encode()) if mm else "?")
