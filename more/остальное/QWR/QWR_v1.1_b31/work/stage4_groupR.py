# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

GROUP_R = r'''    # --- group R: P2 regression (этап 4) ---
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
'''
rep("    # --- group V: vol — части монолита (блок 25, этап 1) ---", GROUP_R + "    # --- group V: vol — части монолита (блок 25, этап 1) ---")

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("group R OK:", len(src.encode()))
