# -*- coding: utf-8 -*-
"""Негативные тесты P2-30/32/33/36 (код-фиксы этапа 4). PASS = дефект закрыт.
На b29 ожидается FAIL, на b30 — PASS. Запуск: python3 work/p2_negative.py --root QWR_v1.1
P2-29/34/35 — доки/золотой, не код-фиксы; негатив-on-old для них не требуется (требование было P0/P1)."""
import argparse, datetime, json, os, shutil, subprocess, sys, tempfile
AP = argparse.ArgumentParser(); AP.add_argument("--root", required=True); ARGS = AP.parse_args()
ROOT = os.path.abspath(ARGS.root); TMP = tempfile.mkdtemp(prefix="p2neg_")
QWR = os.path.join("qwr", "bot", "bin", "qwr.py")
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def mkenv(dst):
    e = dict(os.environ); e["QWR_ROOT"] = dst; e["QWR_NO_SELFTEST"] = "1"
    for k in ("QWR_API_URL", "QWR_REPO", "QWR_TOKEN", "QWR_API"): e.pop(k, None)
    return e
def run(dst, *args):
    r = subprocess.run([sys.executable, os.path.join(dst, QWR), *args], capture_output=True, text=True, env=mkenv(dst), cwd=dst)
    return r.returncode, r.stdout.strip(), r.stderr.strip()
def w(dst, rel, body):
    p = os.path.join(dst, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(body)
def rd(dst, rel):
    p = os.path.join(dst, rel); return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
def mkrepo(name):
    d = os.path.join(TMP, name)
    if os.path.isdir(d): shutil.rmtree(d)
    shutil.copytree(ROOT, d)
    for sub in ("fixrealm", "qwr/bot/a2a", "qwr/quarantine"): shutil.rmtree(os.path.join(d, sub), ignore_errors=True)
    for base, dirs, fs in os.walk(d):
        for x in list(dirs):
            if x == "__pycache__": shutil.rmtree(os.path.join(base, x), ignore_errors=True)
    run(d, "init"); run(d, "manifest", "--build", "26"); return d
def ver(d):
    m = json.loads(rd(d, "MANIFEST.json")); return f'{m.get("composite","QWR:")}_b{m.get("build",26)}'
def mkcard(d, cid, truth="emp", nov="knw", data=None, extra=""):
    v = ver(d)
    body = (f"# {cid}\n\nформулировка: тест {cid}\nистина: {truth}\nновизна: {nov}\nметод: прогон\n"
            f"польза: active\nопора: abs\nпровенанс: черновик агента selftest {now()}\nверсия: {v}\n")
    if truth == "hyp": body += "параметр: n\nэталон: e источник: s\nтест: 1e4\nпол: ссылка\nприз: инвариант ранг:высокий\nсмена предмета: нет\n"
    body += "\n## Самопроверка\n\nпроверено, нарушений нет\n\n## Допущения\n\nнет\n" + extra
    w(d, f"fixrealm/cards/{cid}.md", body)
    dref = ""
    if data: w(d, f"fixrealm/data/{cid}.tsv", data); dref = f"fixrealm/data/{cid}.tsv"
    with open(os.path.join(d, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"{cid}\t{truth}\t{nov}\tтест {cid}\tпрогон\tfixrealm/cards/{cid}.md\t{dref}\t\tactive\t{v}\t{now()}\tselftest\n")
S = []
def scenario(pid, name):
    def deco(fn): S.append((pid, name, fn)); return fn
    return deco

@scenario("P2-30", "читатели inbox read/task list/ledger show/birth list/branch get/depend get")
def _():
    d = mkrepo("p30"); mkcard(d, "A9800", data="x\ty\n1\t2\n"); mkcard(d, "A9801", truth="hyp", nov="unc")
    run(d, "claim", "--role", "PLN", "--owner", "pa")
    run(d, "task", "new", "--id", "T9800", "--role", "PLN", "--owner", "pa", "--block", "A9800-A9810",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9800")
    run(d, "birth", "--owner", "pa", "--role", "PLN", "--task", "T9800")
    run(d, "inbox", "--from", "pa", "--to", "WRK", "--kind", "note", "--text", "приветствие", "--role", "PLN", "--owner", "pa")
    run(d, "branch", "new", "--point", "B9800", "--question", "q", "--by", "pa", "--role", "PLN", "--owner", "pa")
    run(d, "depend", "add", "--id", "A9801", "--base", "A9800", "--by", "pa", "--role", "PLN", "--owner", "pa")
    checks = []
    rc, o, _ = run(d, "task", "list"); checks.append(rc == 0 and "T9800" in o)
    rc, o, _ = run(d, "ledger", "show"); checks.append(rc == 0 and "T9800" in o)
    rc, o, _ = run(d, "birth", "list"); checks.append(rc == 0 and "pa" in o)
    rc, o, _ = run(d, "inbox", "read"); checks.append(rc == 0 and "приветствие" in o)
    rc, o, _ = run(d, "branch", "get", "--point", "B9800"); checks.append(rc == 0 and "B9800" in o)
    rc, o, _ = run(d, "depend", "get", "--id", "A9801"); checks.append(rc == 0 and "A9800" in o)
    return all(checks), f"{sum(checks)}/6 читателей"

@scenario("P2-32", "INDEX.md/CEILING.md перегенерируются после мутаций")
def _():
    d = mkrepo("p32"); run(d, "claim", "--role", "PLN", "--owner", "pa"); v = ver(d)
    w(d, "fixrealm/cards/A9803.md", "# A9803\n\nформулировка: т\nистина: hyp\nновизна: unc\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента pa\nверсия: " + v + "\nпараметр: n\nэталон: e источник: s\nтест: 1e4\nпол: ссылка\nприз: инвариант ранг:высокий\nсмена предмета: нет\n\n## Допущения\n\nнет\n")
    run(d, "index", "append", "--row", f"A9803\thyp\tunc\tтест\tпрогон\tfixrealm/cards/A9803.md\t\t\tactive\t{v}\t{now()}\tpa", "--role", "PLN", "--owner", "pa", "--by", "pa")
    imd = os.path.join(d, "fixrealm", "INDEX.md")
    ok_idx = os.path.isfile(imd) and "A9803" in rd(d, "fixrealm/INDEX.md")
    run(d, "ceiling", "set", "--key", "ops", "--value", "1e6", "--role", "PLN", "--owner", "pa", "--by", "pa")
    ok_ceil = os.path.isfile(os.path.join(d, "fixrealm", "CEILING.md"))
    return ok_idx and ok_ceil, f"index={ok_idx} ceiling={ok_ceil}"

@scenario("P2-33", "lint называет неполноту, не сироту")
def _():
    d = mkrepo("p33"); v = ver(d)
    w(d, "fixrealm/cards/A9804.md", "# A9804\n\nформулировка: т\nистина: emp\nновизна: knw\nметод: прогон\nпольза: active\nопора: abs\nпровенанс: черновик агента pa\nверсия: " + v + "\n\n## Допущения\n\nнет\n")
    with open(os.path.join(d, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f:
        f.write(f"A9804\temp\tknw\tтест\tпрогон\tfixrealm/cards/A9804.md\t\t\tactive\t{v}\t{now()}\tpa\n")
    rc, o, e = run(d, "lint")
    return rc == 1 and "неполнота" in o and "сирот" not in o, o[:100]

@scenario("P2-36", "doctor --quiet: только вердикт, без построчных PASS")
def _():
    d = mkrepo("p36")
    rc, o, e = run(d, "doctor", "--quiet")
    return rc == 0 and "DOCTOR OK" in o and "PASS\t" not in o, (o + e)[:100]

def main():
    npass = nfail = 0
    for pid, name, fn in S:
        try: ok, detail = fn()
        except Exception as ex: ok, detail = False, f"EXC {ex}"
        print(f"{'PASS' if ok else 'FAIL'}\t{pid}\t{name}\t{detail}")
        npass += ok; nfail += (not ok)
    print(f"\nP2 NEGATIVE: PASS={npass} FAIL={nfail} (PASS=дефект закрыт)")
    shutil.rmtree(TMP, ignore_errors=True)
    return 0 if nfail == 0 else 1
if __name__ == "__main__":
    sys.exit(main())
