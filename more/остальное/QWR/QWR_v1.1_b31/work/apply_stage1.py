#!/usr/bin/env python3
"""Этап 1: патч qwr.py (vol-блок, MONVOL в upgrade/ANALYSIS_PATTERNS, CLI, тесты V, фикс 15.11)."""
import ast, sys

P = "QWR_v1.1/qwr/bot/bin/qwr.py"
src = open(P, encoding="utf-8").read()
orig_len = len(src.encode("utf-8"))

def rep(old, new, cnt=1):
    global src
    n = src.count(old)
    assert n == cnt, f"ожидал {cnt} вхождений, нашёл {n}: {old[:80]!r}"
    src = src.replace(old, new)

# 1. ANALYSIS_PATTERNS: MONVOL
rep('ANALYSIS_PATTERNS = ["*MONOLITH*.md","CHANGELOG.md","REMOVED.txt","MEASURE*.md","*.analysis.md"]',
    'ANALYSIS_PATTERNS = ["*MONOLITH*.md","*MONVOL*.md","CHANGELOG.md","REMOVED.txt","MEASURE*.md","*.analysis.md"]')

# 2. upgrade: карантин MONVOL так же, как MONOLITH
rep('            elif "MONOLITH" in f.upper() and f.endswith(".md"):\n'
    '                anomalies.append((p, None, "монолит только для анализа"))',
    '            elif ("MONOLITH" in f.upper() or "MONVOL" in f.upper()) and f.endswith(".md"):\n'
    '                anomalies.append((p, None, "монолит/часть только для анализа"))')

# 3. decompile: русское имя команды vol
rep('"upgrade": "обновление поставки", "unpack": "разбор монолита", "init": "создание каркаса",',
    '"upgrade": "обновление поставки", "unpack": "разбор монолита", "vol": "части монолита", "init": "создание каркаса",')

# 4. тест 15.11: детерминированный выбор черновика (не эталон таблицы)
rep('    drafts = [f for f in os.listdir(os.path.join(ir, "fixrealm", "data")) if f.startswith("INTAKE-") and f.endswith(".tsv")]',
    '    drafts = sorted(f for f in os.listdir(os.path.join(ir, "fixrealm", "data")) if re.fullmatch(r"INTAKE-\\d+\\.tsv", f))')

# 5. vol-блок перед баннером init
vol = open("work/vol_block.py", encoding="utf-8").read().rstrip("\n") + "\n"
banner = "# ---------- init (21.2: idempotent tool operation, never overwrites) ----------"
rep(banner, vol + "\n" + banner)

# 6. золотые случаи V перед финальным итогом selftest
tests = open("work/vol_tests.py", encoding="utf-8").read().rstrip("\n") + "\n"
marker = "    shutil.rmtree(tmp, ignore_errors=True)\n    allok = True"
rep(marker, tests + marker)

# 7. CLI: субпарсер vol + dispatch
rep('    sub.add_parser("lint")\n    a = ap.parse_args()',
    '    sub.add_parser("lint")\n'
    '    vl = sub.add_parser("vol"); vl.add_argument("sub", choices=["pack","check","join","renumber","diff"])\n'
    '    for x in ["--max-bytes","--target","--out","--file","--dir","--old","--new"]: vl.add_argument(x)\n'
    '    a = ap.parse_args()')
rep('"resume":cmd_resume,"upgrade":cmd_upgrade,"unpack":cmd_unpack,',
    '"resume":cmd_resume,"upgrade":cmd_upgrade,"unpack":cmd_unpack,"vol":cmd_vol,')

ast.parse(src)
assert src.endswith("\n") and not src.endswith("\n\n")
assert not any(l.strip() == "`" * 3 for l in src.splitlines()), "тройные кавычки в исходнике"
assert not any(l.startswith("### Файл `") for l in src.splitlines()), "строка-маркер в исходнике"
open(P, "w", encoding="utf-8").write(src)
print(f"PATCH OK: {orig_len} -> {len(src.encode('utf-8'))} Б, ast.parse OK")
