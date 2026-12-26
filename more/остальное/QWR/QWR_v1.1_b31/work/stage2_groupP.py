# -*- coding: utf-8 -*-
"""Этап 2: лимит агентов для task-замков + регрессионная группа P (P0-1..11)."""
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# P0-7: лимит считается по ВСЕМ живым замкам, включая task-замки
rep('''        if not a.task:
            live = [m for m in remote if lock_live(m)]
            if len(live) >= CEILINGS["agents_max"]:
                print("422 лимит три агента"); return 1''',
'''        live = [m for m in remote if lock_live(m)]
        if len(live) >= CEILINGS["agents_max"]:
            print("422 лимит три агента"); return 1''')
rep('''    if not a.task:
        live = [m for m in read_locks() if lock_live(m)]
        if len(live) >= CEILINGS["agents_max"]:
            print("422 лимит три агента"); return 1''',
'''    live = [m for m in read_locks() if lock_live(m)]
    if len(live) >= CEILINGS["agents_max"]:
        print("422 лимит три агента"); return 1''')

GROUP_P = '''    # --- group P: P0 regression (этап 2) — негативные тесты, обязанные падать на b27 ---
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
    mkcard(pr, "A9500", truth="emp", nov="knw", data="x\\n1\\n")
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
    w(pr4, "fixrealm/cards/A9502.md", "# A9502\\nистина: emp\\nновизна: knw\\nметод: прогон\\nпольза: active\\nопора: abs\\nпровенанс: черновик агента z\\nверсия: QWR:t\\n\\n## Допущения\\n\\nнет\\n")
    w(pr4, "fixrealm/data/A9502.tsv", "x\\n1\\n")
    with open(os.path.join(pr4, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"A9502\\temp\\tknw\\tт\\tпрогон\\tfixrealm/cards/A9502.md\\tfixrealm/data/A9502.tsv\\t\\tactive\\tQWR:t\\t{now()}\\tz\\n")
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
    mkcard(p2, "A9500", truth="emp", nov="knw", data="x\\n1\\n")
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
    rc, out = run(p2, "index", "append", "--row", "A9500\\temp\\tknw\\tт\\tпрогон\\tcards/A9500.md\\t\\t\\tactive\\tQWR:t\\t" + now() + "\\tx")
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
    mkcard(p2, "A9510", truth="prf", nov="knw", proof=True, data="x\\n1\\n")
    w(p2, "qwr/bot/a2a/tasks/T9510.tsv",
      json.dumps({"id": "T9510", "role": "WRK", "owner": "pa", "block": "A9510-A9510", "card": "A9510", "branch": "T9510"})
      + "\\n" + f"{now()}\\tpa\\tdone\\tA9510 проверено своим агентом\\n")
    rc, out = run(p2, "cascade", "--id", "A9510", "--verdict", "prf", "--by", "pa", "--role", "PLN", "--owner", "pa")
    ck("P0-8 prf требует CHK другим агентом, не свою done WRK", rc == 1 and "другим агентом" in out, out)
    # P0-9: ref без контрпримера отказывает
    mkcard(p2, "A9511", truth="emp", nov="knw", data="x\\n1\\n")
    rc, out = run(p2, "cascade", "--id", "A9511", "--verdict", "ref", "--by", "pa", "--role", "PLN", "--owner", "pa")
    ck("P0-9 ref без артефакта-контрпримера отказывает", rc == 1 and "контрпример" in out, out)
    # P0-10: index emp->prf без основания отказывает
    mkcard(p2, "A9512", truth="emp", nov="knw", data="x\\n1\\n")
    rc, out = run(p2, "index", "append", "--role", "PLN", "--owner", "pa",
                  "--row", f"A9512\\tprf\\tknw\\tт\\tпрогон\\tfixrealm/cards/A9512.md\\tfixrealm/data/A9512.tsv\\t\\tactive\\t{composite_ver()}\\t{now()}\\tpa")
    ck("P0-10 index emp->prf без доказательства+CHK отказывает", rc == 1, out)
    # P0-11: precheck eval-escape закрыт AST-интерпретатором
    w(p2, "fixrealm/data/esc.tsv", "x\\n1\\n")
    rc, out = run(p2, "precheck", "--data", "fixrealm/data/esc.tsv", "--predicate", "(1).__class__")
    ck("P0-11 precheck escape ().__class__ отклонён", rc == 1 and "ошибок 1" in out, out)
'''
rep("    # --- group V: vol — части монолита (блок 25, этап 1) ---\n", GROUP_P + "    # --- group V: vol — части монолита (блок 25, этап 1) ---\n")

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("group P inserted:", len(src.encode()))
