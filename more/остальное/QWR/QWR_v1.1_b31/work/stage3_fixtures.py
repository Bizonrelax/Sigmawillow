# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

rep('''    rc, out = run(dst, "report", "--role", "WRK", "--owner", "agentA", "--task", "T9002",
                  "--result", "тест", "--shift", "диапазон", "--read", "qwr/bot/GATE.txt")''',
'''    rc, out = run(dst, "report", "--role", "WRK", "--owner", "agentA", "--task", "T9002",
                  "--result", "тест", "--shift", "диапазон", "--read", "qwr/bot/GATE.txt",
                  "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")''')
rep('    rc, out = run(cr, "report", "--role", "WRK", "--owner", "c1", "--task", "T9100", "--result", "тест")',
    '    rc, out = run(cr, "report", "--role", "WRK", "--owner", "c1", "--task", "T9100", "--result", "тест", "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")')
rep('''            open(cp, "w", encoding="utf-8").write(t)
    has_git = shutil.which("git") is not None''',
'''            open(cp, "w", encoding="utf-8").write(t)
    run(dst, "index", "md")
    has_git = shutil.which("git") is not None''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("stage3 fixtures OK:", len(src.encode()))
