# -*- coding: utf-8 -*-
"""Негативные сценарии P0 против произвольной поставки (--root).
PASS = дефект закрыт (отказ наблюдается). На старом коде (b27) ожидается FAIL = дефект присутствует.
Запуск: python3 work/p0_negative.py --root work/baseline_b27  и  --root QWR_v1.1"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, datetime

ap = argparse.ArgumentParser(); ap.add_argument("--root", required=True)
A = ap.parse_args()
SRC = os.path.abspath(A.root)
QREL = "qwr/bot/bin/qwr.py"
EXPECTED = [l.strip() for l in open(os.path.join(SRC, "MANIFEST.json"), encoding="utf-8")] if False else None
man = json.load(open(os.path.join(SRC, "MANIFEST.json"), encoding="utf-8"))
FILES = list(man["files"])
tmp = tempfile.mkdtemp(prefix="p0neg_")
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def mkrepo(name):
    d = os.path.join(tmp, name)
    for rel in FILES:
        s = os.path.join(SRC, rel)
        if os.path.isfile(s):
            t = os.path.join(d, rel); os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copyfile(s, t)
    return d
def run(d, *args):
    e = dict(os.environ); e["QWR_ROOT"] = d
    for k in ("QWR_API_URL","QWR_REPO","QWR_TOKEN","QWR_API"): e.pop(k, None)
    r = subprocess.run([sys.executable, os.path.join(d, QREL), *args], capture_output=True, text=True, env=e, cwd=d)
    return r.returncode, r.stdout.strip()
def w(d, rel, body):
    p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p,"w",encoding="utf-8").write(body)
def mkcard(d, cid, truth="emp", nov="knw", proof=False, data=None):
    body = (f"# {cid}\n\nформулировка: тест {cid}\nистина: {truth}\nновизна: {nov}\nметод: прогон\nпольза: active\n"
            f"опора: abs\nпровенанс: черновик агента selftest {now()}\nверсия: QWR:test\n")
    if proof: body += "\n## Доказательство\n\nписьменное доказательство тестовое\n"
    if truth == "hyp":
        body += ("параметр: n\nэталон: fixrealm/data/ET.tsv источник: ручной счёт\nтест: 1e4\n"
                 "пол: доказано в литературе\nприз: инвариант ранг:высокий\nсмена предмета: нет\n")
    body += "\n## Самопроверка\n\nпроверено на данных\n\n## Допущения\n\nнет\n"
    w(d, f"fixrealm/cards/{cid}.md", body)
    if data: w(d, f"fixrealm/data/{cid}.tsv", data)
    row = f"{cid}\t{truth}\t{nov}\tтест {cid}\tпрогон\tfixrealm/cards/{cid}.md\t"
    row += (f"fixrealm/data/{cid}.tsv" if data else "") + f"\t\tactive\tQWR:test\t{now()}\tselftest\n"
    with open(os.path.join(d,"fixrealm","INDEX.tsv"),"a",encoding="utf-8") as f: f.write(row)

results = []
def ck(pid, name, ok, detail=""):
    results.append((pid, name, ok, detail))

# P0-2 publish red / lever force / local honest
pr = mkrepo("pub"); run(pr,"init"); run(pr,"manifest","--build","26")
run(pr,"claim","--role","PLN","--owner","pa")
run(pr,"report","--role","WRK","--owner","pa","--task","T9500","--result","x","--state","КРАСНО","--verdict","ПУБЛИКОВАТЬ")
rc,out = run(pr,"publish","--api","local"); ck("P0-2","publish при КРАСНО отчёте отказывает", rc==1, out[:60])
rc,out = run(pr,"lever","--line","РЫЧАГ: ПУБЛИКУЙ"); ck("P0-2","рычаг ПУБЛИКУЙ не форсит ЗЕЛЕНО", rc==1, out[:60])
run(pr,"report","--role","WRK","--owner","pa","--task","T9500","--result","x","--state","ЗЕЛЕНО","--verdict","ПУБЛИКОВАТЬ")
mkcard(pr,"A9500",data="x\n1\n"); run(pr,"journal","--text","этап","--by","pa","--role","PLN","--owner","pa")
rc,out = run(pr,"publish","--api","local"); ck("P0-2","local честно: нет PUSH OK", rc==0 and "PUSH OK" not in out, out[:60])
# P0-3 fixation
pr3 = mkrepo("fix"); run(pr3,"init"); run(pr3,"manifest","--build","26")
run(pr3,"report","--role","WRK","--owner","z","--result","x","--state","ЗЕЛЕНО","--verdict","ПУБЛИКОВАТЬ")
rc,out = run(pr3,"publish","--api","local"); ck("P0-3","publish без фиксации отказывает", rc==1 and "фиксация" in out, out[:60])
# P0-3 selfcheck
pr4 = mkrepo("self"); run(pr4,"init"); run(pr4,"manifest","--build","26"); run(pr4,"claim","--role","PLN","--owner","z")
run(pr4,"report","--role","WRK","--owner","z","--result","x","--state","ЗЕЛЕНО","--verdict","ПУБЛИКОВАТЬ")
w(pr4,"fixrealm/cards/A9502.md","# A9502\nистина: emp\nновизна: knw\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента z\nверсия: QWR:t\n\n## Допущения\n\nнет\n")
w(pr4,"fixrealm/data/A9502.tsv","x\n1\n")
with open(os.path.join(pr4,"fixrealm","INDEX.tsv"),"a",encoding="utf-8") as f:
    f.write(f"A9502\temp\tknw\tт\tпрогон\tfixrealm/cards/A9502.md\tfixrealm/data/A9502.tsv\t\tactive\tQWR:t\t{now()}\tz\n")
run(pr4,"journal","--text","этап","--by","z","--role","PLN","--owner","z")
rc,out = run(pr4,"publish","--api","local"); ck("P0-3","publish без Самопроверки отказывает", rc==1 and "Самопроверка" in out, out[:60])
# P0-1 merge no report
pr6 = mkrepo("merge"); run(pr6,"init"); run(pr6,"manifest","--build","26")
rc,out = run(pr6,"merge","--api","local"); ck("P0-1","merge без отчёта отказывает", rc==1 and "отчёт" in out, out[:60])
# guard sandbox
p2 = mkrepo("guard"); run(p2,"init"); run(p2,"manifest","--build","26"); run(p2,"claim","--role","PLN","--owner","pa")
mkcard(p2,"A9500",data="x\n1\n")
run(p2,"claim","--role","WRK","--owner","po","--task","T9520")
rc,out = run(p2,"guard","--role","WRK","--owner","po","--paths","qwr/bot/a2a/tasks/T9521.tsv","--intent","append","--task","T9521")
ck("P0-4","guard задача из замка", rc==1 and "из замка" in out, out[:60])
run(p2,"release","--role","WRK","--owner","po","--task","T9520")
rc,out = run(p2,"depend","add","--id","A9500","--base","A9500","--by","x"); ck("P0-5","depend без роли отказ", rc==1 and "обязательны" in out, out[:60])
rc,out = run(p2,"cascade","--id","A9500","--verdict","ref","--by","x"); ck("P0-5","cascade без роли отказ", rc==1 and "обязательны" in out, out[:60])
rc,out = run(p2,"journal","--text","x","--by","x"); ck("P0-5","journal без роли отказ", rc==1 and "обязательны" in out, out[:60])
rc,out = run(p2,"branch","new","--point","P95","--question","q","--by","x"); ck("P0-5","branch без роли отказ", rc==1 and "обязательны" in out, out[:60])
rc,out = run(p2,"guard","--role","PLN","--owner","pa","--paths","fixrealm/data/CASCADE-1.md","--intent","create")
ck("P0-6","PLN создаёт CASCADE (честный путь)", rc==0, out[:60])
run(p2,"claim","--role","WRK","--owner","po")
rc,out = run(p2,"guard","--role","WRK","--owner","po","--paths","fixrealm/DEPEND.tsv","--intent","append")
ck("P0-6","WRK аппендит DEPEND", rc==0, out[:60])
run(p2,"release","--role","WRK","--owner","po")
run(p2,"claim","--role","WRK","--owner","pb"); run(p2,"claim","--role","EUR","--owner","pc")
rc,out = run(p2,"claim","--role","WRK","--owner","pd","--task","T9570"); ck("P0-7","четвёртый живой замок отклонён", rc==1 and "лимит" in out, out[:60])
run(p2,"release","--role","WRK","--owner","pb"); run(p2,"release","--role","EUR","--owner","pc")
mkcard(p2,"A9510",truth="prf",proof=True,data="x\n1\n")
w(p2,"qwr/bot/a2a/tasks/T9510.tsv", json.dumps({"id":"T9510","role":"WRK","owner":"pa","block":"A9510-A9510","card":"A9510","branch":"T9510"})+"\n"+f"{now()}\tpa\tdone\tA9510 проверено\n")
rc,out = run(p2,"cascade","--id","A9510","--verdict","prf","--by","pa","--role","PLN","--owner","pa")
ck("P0-8","prf требует CHK другим агентом", rc==1 and "другим агентом" in out, out[:60])
mkcard(p2,"A9511",data="x\n1\n")
rc,out = run(p2,"cascade","--id","A9511","--verdict","ref","--by","pa","--role","PLN","--owner","pa")
ck("P0-9","ref без контрпримера отказ", rc==1 and "контрпример" in out, out[:60])
mkcard(p2,"A9512",data="x\n1\n")
rc,out = run(p2,"index","append","--role","PLN","--owner","pa","--row",f"A9512\tprf\tknw\tт\tпрогон\tfixrealm/cards/A9512.md\tfixrealm/data/A9512.tsv\t\tactive\tQWR:test\t{now()}\tpa")
ck("P0-10","index emp->prf без основания отказ", rc==1, out[:60])
w(p2,"fixrealm/data/esc.tsv","x\n1\n")
rc,out = run(p2,"precheck","--data","fixrealm/data/esc.tsv","--predicate","(1).__class__")
ck("P0-11","precheck escape отклонён", rc==1 and "ошибок 1" in out, out[:60])

npass = sum(1 for r in results if r[2]); nfail = len(results)-npass
for pid,name,ok,detail in results:
    print(f"{'PASS' if ok else 'FAIL'}\t{pid}\t{name}\t{detail}")
print(f"\nИТОГ [{A.root}]: {npass} PASS / {nfail} FAIL (PASS=дефект закрыт)")
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(0 if nfail==0 else 1)
