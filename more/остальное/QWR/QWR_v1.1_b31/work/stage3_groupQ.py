# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

GROUP_Q = r'''    # --- group Q: P1 regression (этап 3) ---
    qr = mkrepo("p1reg"); run(qr, "init"); run(qr, "manifest", "--build", "26")
    qbig = "значение\tтест\n" + "".join(f"{i}\t{i*i}\n" for i in range(80))
    qfill = "пересказ: " + "слово " * 160 + "\n"
    qseed = "параметр: x=1\nэталон: e\nисточник: s\nалгоритм: a\nсложность: 1\nдиапазон: n<=10\n"
    # P1-12 дрейф по содержимому карточек
    mkcard(qr, "A9600", truth="emp", nov="knw", data=qbig, extra=qfill)
    run(qr, "index", "check")
    w(qr, "fixrealm/cards/A9600.md", rd(qr, "fixrealm/cards/A9600.md").replace("истина: emp", "истина: hyp"))
    rc, out = run(qr, "slice", "--by", "qa")
    ck("P1-12 дрейф ловится по содержимому карточек", rc == 0 and json.loads(out).get("drift", 0) >= 1, out)
    # P1-13 ready исключает замороженные ветки
    run(qr, "claim", "--role", "PLN", "--owner", "qa")
    run(qr, "task", "new", "--id", "T9601", "--role", "PLN", "--owner", "qa", "--block", "A9601-A9610",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9601")
    run(qr, "park", "set", "--branch", "B9601", "--reason", "тупик")
    rc, out = run(qr, "slice", "--by", "qa")
    ck("P1-13 slice.ready исключает замороженные ветки", rc == 0 and "T9601" not in json.loads(out).get("ready", []), out)
    # P1-14 lint не падает IndexError на короткой строке
    w(qr, "fixrealm/cards/A9602.md", "# A9602\n\nфраза: тест\nистина: hyp\nновизна: unc\n" + qseed)
    w(qr, "fixrealm/data/V9602.md", "# V9602\ncid: A9602\nтело\n")
    with open(os.path.join(qr, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write("A9602\thyp\tunc\n")
    rc, out = run(qr, "lint")
    ck("P1-14 lint не падает IndexError на короткой строке", rc == 1 and "колонки" in out and "Traceback" not in out, out[:200])
    # P1-15 строка INDEX не 12 колонок
    rc, out = run(qr, "index", "append", "--row", "A9603\temp\tknw", "--role", "PLN", "--owner", "qa")
    ck("P1-15 строка INDEX не 12 колонок отклонена", rc == 1 and "12 колонок" in out, out)
    # P1-16 LaTeX
    mkcard(qr, "A9604", truth="hyp", nov="unc", data=None, extra="формула: $x^2$ + y\n")
    rc, out = run(qr, "lint")
    ck("P1-16 lint ловит LaTeX", rc == 1 and "LaTeX" in out, out)
    # P1-16 цикл DEPEND
    mkcard(qr, "A9605", truth="hyp", nov="unc", data=None, extra=qseed)
    mkcard(qr, "A9606", truth="hyp", nov="unc", data=None, extra=qseed)
    run(qr, "depend", "set", "--id", "A9605", "--base", "A9606", "--role", "PLN", "--owner", "qa")
    run(qr, "depend", "set", "--id", "A9606", "--base", "A9605", "--role", "PLN", "--owner", "qa")
    rc, out = run(qr, "lint")
    ck("P1-16 lint ловит цикл DEPEND", rc == 1 and "цикл DEPEND" in out, out)
    # P1-17 flow видит GOTO внутри IF
    w(qr, "qwr/bot/mod/zztest.txt", "SUB X\nDIM x\nIF cond THEN GOTO NOWHERE\nRETURN\n")
    rc, out = run(qr, "flow")
    ck("P1-17 flow видит GOTO внутри IF", rc == 1 and "без метки" in out, out)
    os.remove(os.path.join(qr, "qwr", "bot", "mod", "zztest.txt"))
    # P1-18 cost 0 / потолок выше жёсткого максимума
    rc, out = run(qr, "task", "new", "--id", "T9607", "--role", "PLN", "--owner", "qa", "--block", "A9607-A9610",
        "--cost", "0", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9607")
    ck("P1-18 задача с нулевой оценкой отклонена", rc == 1, out)
    rc, out = run(qr, "task", "new", "--id", "T9608", "--role", "PLN", "--owner", "qa", "--block", "A9608-A9610",
        "--cost", "1e6", "--ceiling", "1e30", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9608")
    ck("P1-18 потолок выше жёсткого максимума отклонён", rc == 1 and "жёсткого" in out, out)
    # P1-19 report state/verdict/reason/exact-source
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест")
    ck("P1-19 отчёт без состояния отклонён", rc == 1 and "СОСТОЯНИЕ" in out, out)
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--reason", "один два три четыре пять шесть семь восемь девять десять одиннадцать")
    ck("P1-19 причина вердикта >10 слов отклонена", rc == 1 and "10 слов" in out, out)
    rc, out = run(qr, "report", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--result", "тест",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--exact", "100")
    ck("P1-19 точный расход без источника отклонён", rc == 1 and "источник" in out, out)
    # P1-20 предметный бюджет не выше входа
    run(qr, "ceiling", "set", "--key", "tokens", "--value", "max", "--role", "PLN", "--owner", "qa")
    rc, out = run(qr, "budget", "--task", "T9601")
    ck("P1-20 предметный бюджет не выше входа 18000", rc == 0 and json.loads(out).get("budget", 99999) <= 18000, out)
    # P1-21 ветка returned
    rc, out = run(qr, "branch", "new", "--id", "B9609", "--role", "PLN", "--owner", "qa",
        "--question", "q", "--hypothesis", "h", "--status", "returned")
    ck("P1-21 ветка со статусом returned принимается", rc == 0, out)
    # P1-22 свежий след на чужой задаче не держит замок
    w(qr, "qwr/bot/a2a/tasks/T9608.tsv", "ts\towner\tstatus\tnote\n")
    with open(os.path.join(qr, "qwr", "bot", "a2a", "tasks", "T9608.tsv"), "a", encoding="utf-8") as f:
        f.write(f"{now()}\tghost\twork\tслед на другой задаче\n")
    w(qr, "qwr/bot/a2a/locks/task-T9601.json", json.dumps({"role": "WRK", "owner": "ghost", "task": "T9601", "epoch": 1, "born_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")}))
    rc, out = run(qr, "release", "--role", "WRK", "--owner", "qa", "--task", "T9601", "--stale")
    ck("P1-22 свежий след на чужой задаче не держит замок", rc == 0, out)
    # P1-22 продление аренды при активности
    w(qr, "qwr/bot/a2a/locks/task-T9601.json", json.dumps({"role": "WRK", "owner": "qa", "task": "T9601", "epoch": 2, "born_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=120)).strftime("%Y-%m-%dT%H:%M:%SZ")}))
    run(qr, "task", "status", "--id", "T9601", "--status", "work", "--owner", "qa", "--note", "активность")
    _lk = json.loads(rd(qr, "qwr/bot/a2a/locks/task-T9601.json"))
    ck("P1-22 аренда продлевается при активности", age_min(_lk["born_at"]) < 1, str(_lk["born_at"]))
    # P1-26 распознавание версии git
    ck("P1-26 git<2.28 распознаётся", not _git_version_ok("git version 2.20.0") and _git_version_ok("git version 2.39.5"), "")
    # P1-27 только предметный слой %s
    w(qr, "qwr/bot/dict/common.kv", "%c1 подсадка\n")
    rc, out = run(qr, "dict", "load", "--codes", "%c1")
    ck("P1-27 слой %c не принимается (только %s)", rc == 1 and "неизвестный" in out, out)
    run(qr, "release", "--role", "PLN", "--owner", "qa")
'''
rep("    # --- group V: vol — части монолита (блок 25, этап 1) ---", GROUP_Q + "    # --- group V: vol — части монолита (блок 25, этап 1) ---")

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("group Q + orphan fix OK:", len(src.encode()))
