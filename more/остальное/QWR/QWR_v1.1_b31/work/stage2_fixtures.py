# -*- coding: utf-8 -*-
"""Этап 2: обновление фикстур selftest под обязательные гейты P0. Запускать после stage2_code.py."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f"ожидал {n}, нашёл {c}: {old[:90]!r}"
    src = src.replace(old, new)

# mkcard: раздел Самопроверка (precheck-фиксация)
rep('        body += "\\n## Допущения\\n\\nнет\\n" + extra',
    '        body += "\\n## Самопроверка\\n\\nпроверено на сохранённых данных, нарушений нет\\n"\n'
    '        body += "\\n## Допущения\\n\\nнет\\n" + extra')

# group A: фиксация этапа до publish; убрать поздний дубль mkcard A9001
rep('''    rc, out = run(dst, "publish", "--state", "КРАСНО", "--verdict", "ПУБЛИКОВАТЬ"); ck("A красное не пушится", rc == 1, out)''',
'''    mkcard(dst, "A9001", truth="prf", nov="knw", proof=True, data="x\\n2\\n4\\n")
    run(dst, "journal", "--text", "этап T9002 фиксирован", "--by", "agentA", "--role", "PLN", "--owner", "agentA")
    rc, out = run(dst, "publish", "--state", "КРАСНО", "--verdict", "ПУБЛИКОВАТЬ"); ck("A красное не пушится", rc == 1, out)''')
rep('''    mkcard(dst, "A9001", truth="prf", nov="knw", proof=True, data="x\\n2\\n4\\n")
    rc, out = run(dst, "lint"); ck("A lint полной карточки", rc == 0, out)''',
'''    rc, out = run(dst, "lint"); ck("A lint полной карточки", rc == 0, out)''')

# cascade 8.4: роль + контрпример
rep('''    run(dst, "depend", "add", "--id", "A9011", "--base", "A9010", "--by", "selftest")
    run(dst, "depend", "add", "--id", "A9012", "--base", "A9011", "--by", "selftest")
    rc, out = run(dst, "cascade", "--id", "A9010", "--verdict", "ref", "--by", "selftest", "--reason", "контрпример тестовый")''',
'''    run(dst, "depend", "add", "--id", "A9011", "--base", "A9010", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    run(dst, "depend", "add", "--id", "A9012", "--base", "A9011", "--by", "selftest", "--role", "PLN", "--owner", "agentA")
    w(dst, "fixrealm/data/V9010.md", "# V9010\\nвладелец: agentCHK\\n\\nконтрпример к A9010: при x=0 утверждение нарушается, проверка закрыта\\n")
    rc, out = run(dst, "cascade", "--id", "A9010", "--verdict", "ref", "--by", "selftest", "--reason", "контрпример тестовый", "--role", "PLN", "--owner", "agentA")''')

# 8.5: V9013 владелец + precheck роль
rep('    w(dst, "fixrealm/data/V9013.md", f"# V9013\\n\\nпроверка A9013 закрыта другим агентом\\n")',
    '    w(dst, "fixrealm/data/V9013.md", f"# V9013\\nвладелец: agentCHK\\n\\nпроверка A9013 закрыта другим агентом\\n")')
rep('    rc, out = run(dst, "precheck", "--against", "A9013", "--id", "A9014", "--predicate", "x<0", "--by", "selftest")',
    '    rc, out = run(dst, "precheck", "--against", "A9013", "--id", "A9014", "--predicate", "x<0", "--by", "selftest", "--role", "PLN", "--owner", "agentA")')

# 8.6: depend роль + V9015 владелец + cascade prf роль
rep('    run(dst, "depend", "add", "--id", "A9016", "--base", "A9015", "--by", "selftest")',
    '    run(dst, "depend", "add", "--id", "A9016", "--base", "A9015", "--by", "selftest", "--role", "PLN", "--owner", "agentA")')
rep('    w(dst, "fixrealm/data/V9015.md", "# V9015\\n\\nпроверка A9015 закрыта другим агентом\\n")',
    '    w(dst, "fixrealm/data/V9015.md", "# V9015\\nвладелец: agentCHK\\n\\nпроверка A9015 закрыта другим агентом, доказательство проверено\\n")')
rep('    rc, out = run(dst, "cascade", "--id", "A9015", "--verdict", "prf", "--by", "selftest")',
    '    rc, out = run(dst, "cascade", "--id", "A9015", "--verdict", "prf", "--by", "selftest", "--role", "PLN", "--owner", "agentA")')

# merge: реконсиляция дрейфа перед B11 (карточки ↔ INDEX после каскадов)
rep('''    has_git = shutil.which("git") is not None''',
'''    for line in rd(dst, "fixrealm/INDEX.tsv").splitlines()[1:]:
        c = line.split("\\t")
        if len(c) < 3: continue
        cp = os.path.join(dst, "fixrealm", "cards", c[0] + ".md")
        if os.path.isfile(cp):
            t = open(cp, encoding="utf-8").read()
            t = re.sub(r"истина: \\w+", "истина: " + c[1], t)
            t = re.sub(r"новизна: \\w+", "новизна: " + c[2], t)
            open(cp, "w", encoding="utf-8").write(t)
    has_git = shutil.which("git") is not None''')

# fork setups: захват PLN вокруг записи
rep('''    def s_lit(d2):
        mkcard(d2, "A0031", truth="emp", nov="unc")
        run(d2, "task", "new", "--id", "T9030", "--role", "PLN", "--owner", "x", "--block", "A9040-A9041",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")''',
'''    def s_lit(d2):
        mkcard(d2, "A0031", truth="emp", nov="unc")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9030", "--role", "PLN", "--owner", "x", "--block", "A9040-A9041",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")''')
rep('''    def s_pln(d2):
        run(d2, "branch", "new", "--point", "P1", "--card", "A9032", "--question", "q", "--by", "x")
        run(d2, "branch", "new", "--point", "C1", "--parent", "P1", "--question", "q1", "--status", "done", "--by", "x")''',
'''    def s_pln(d2):
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "branch", "new", "--point", "P1", "--card", "A9032", "--question", "q", "--by", "x", "--role", "PLN", "--owner", "x")
        run(d2, "branch", "new", "--point", "C1", "--parent", "P1", "--question", "q1", "--status", "done", "--by", "x", "--role", "PLN", "--owner", "x")
        run(d2, "release", "--role", "PLN", "--owner", "x")''')
rep('''    def s_eur(d2):
        mkcard(d2, "A9034", truth="opn", nov="knw")
        run(d2, "task", "new", "--id", "T9031", "--role", "PLN", "--owner", "x", "--block", "A9042-A9043",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "task", "status", "--id", "T9031", "--owner", "x", "--status", "open")''',
'''    def s_eur(d2):
        mkcard(d2, "A9034", truth="opn", nov="knw")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9031", "--role", "PLN", "--owner", "x", "--block", "A9042-A9043",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")
        run(d2, "claim", "--role", "WRK", "--owner", "x", "--task", "T9031")
        run(d2, "task", "status", "--id", "T9031", "--owner", "x", "--status", "open", "--role", "WRK")
        run(d2, "release", "--role", "WRK", "--owner", "x", "--task", "T9031")''')
rep('''    def s_wrk(d2):
        mkcard(d2, "A9035", truth="emp", nov="knw")
        run(d2, "task", "new", "--id", "T9032", "--role", "PLN", "--owner", "x", "--block", "A9044-A9045",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")''',
'''    def s_wrk(d2):
        mkcard(d2, "A9035", truth="emp", nov="knw")
        run(d2, "claim", "--role", "PLN", "--owner", "x")
        run(d2, "task", "new", "--id", "T9032", "--role", "PLN", "--owner", "x", "--block", "A9044-A9045",
            "--cost", "1e4", "--artifact", "a", "--accept", "b", "--question", "q")
        run(d2, "release", "--role", "PLN", "--owner", "x")''')

# branch br + s_pln: --by x -> +роль (13 вхождений)
rep('"--by", "x")', '"--by", "x", "--role", "PLN", "--owner", "x")', 11)
rep('''    br = mkrepo("branch"); run(br, "init"); run(br, "manifest", "--build", "26")''',
'''    br = mkrepo("branch"); run(br, "init"); run(br, "manifest", "--build", "26")
    run(br, "claim", "--role", "PLN", "--owner", "x")''')

# ceiling cr/ns: захваты + роль
rep('''    cr = mkrepo("ceil"); run(cr, "init"); run(cr, "manifest", "--build", "26")''',
'''    cr = mkrepo("ceil"); run(cr, "init"); run(cr, "manifest", "--build", "26")
    run(cr, "claim", "--role", "PLN", "--owner", "c1")''')
rep('"--by", "c1", "--expected", "полное чтение оснований")',
    '"--by", "c1", "--expected", "полное чтение оснований", "--role", "PLN", "--owner", "c1")')
rep('"--by", "c1")', '"--by", "c1", "--role", "PLN", "--owner", "c1")', 5)
rep('"--by", "owner", "--reason", "тест")', '"--by", "owner", "--reason", "тест", "--role", "PLN", "--owner", "c1")')
rep('''    ns = mkrepo("noshift"); run(ns, "init"); run(ns, "manifest", "--build", "26")''',
'''    ns = mkrepo("noshift"); run(ns, "init"); run(ns, "manifest", "--build", "26")
    run(ns, "claim", "--role", "PLN", "--owner", "n1")''')
rep('"--by", "n1")', '"--by", "n1", "--role", "PLN", "--owner", "n1")')

# park pk: захват
rep('''    pk = mkrepo("park"); run(pk, "init"); run(pk, "manifest", "--build", "26")''',
'''    pk = mkrepo("park"); run(pk, "init"); run(pk, "manifest", "--build", "26")
    run(pk, "claim", "--role", "PLN", "--owner", "p1")''')

# cost dst: роль PLN agentA
rep('    rc, out = run(dst, "cost", "--task", "T9002", "--ops", "2e6", "--sec", "5", "--tokens", "1000", "--by", "agentD")',
    '    rc, out = run(dst, "cost", "--task", "T9002", "--ops", "2e6", "--sec", "5", "--tokens", "1000", "--by", "agentD", "--role", "PLN", "--owner", "agentA")')

# intake ir: захват + роль
rep('''    ir = mkrepo("intake"); run(ir, "init"); run(ir, "manifest", "--build", "26")''',
'''    ir = mkrepo("intake"); run(ir, "init"); run(ir, "manifest", "--build", "26")
    run(ir, "claim", "--role", "PLN", "--owner", "agentI")''')
rep('run(ir, "intake", "--source", "source.md", "--repo", "test/repo")',
    'run(ir, "intake", "--source", "source.md", "--repo", "test/repo", "--role", "PLN", "--owner", "agentI")', 2)

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("fixtures patched:", len(src.encode()), "bytes")
