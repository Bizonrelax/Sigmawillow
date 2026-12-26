# -*- coding: utf-8 -*-
"""Независимый прогонщик негативных тестов P1-12..P1-27.
PASS = дефект закрыт. На старом коде (b28) ожидается FAIL, на новом — PASS.
Запуск: python3 work/p1_negative.py --root QWR_v1.1
"""
import argparse, base64, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AP = argparse.ArgumentParser(); AP.add_argument("--root", required=True)
ARGS = AP.parse_args()
ROOT = os.path.abspath(ARGS.root)
TMP = tempfile.mkdtemp(prefix="p1neg_")
QWR = os.path.join("qwr", "bot", "bin", "qwr.py")

def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def oldts(m=120): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
def mkenv(dst, mock=None):
    e = dict(os.environ); e["QWR_ROOT"] = dst; e["QWR_NO_SELFTEST"] = "1"
    for k in ("QWR_API_URL", "QWR_REPO", "QWR_TOKEN", "QWR_API"): e.pop(k, None)
    if mock: e["QWR_API_URL"] = mock; e["QWR_REPO"] = "test/repo"; e["QWR_TOKEN"] = "dummy"
    return e
def run(dst, *args, env=None):
    r = subprocess.run([sys.executable, os.path.join(dst, QWR), *args], capture_output=True, text=True,
                       env=env or mkenv(dst), cwd=dst)
    return r.returncode, r.stdout.strip(), r.stderr.strip()
def w(dst, rel, body):
    p = os.path.join(dst, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(body)
def rd(dst, rel):
    p = os.path.join(dst, rel); return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
def mkrepo(name):
    d = os.path.join(TMP, name)
    if os.path.isdir(d): shutil.rmtree(d)
    shutil.copytree(ROOT, d)
    for sub in ("fixrealm", "qwr/bot/a2a", "qwr/quarantine"):
        shutil.rmtree(os.path.join(d, sub), ignore_errors=True)
    for base, dirs, fs in os.walk(d):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for x in list(dirs):
            if x == "__pycache__": shutil.rmtree(os.path.join(base, x), ignore_errors=True)
    run(d, "init"); run(d, "manifest", "--build", "26")
    return d
def mkcard(dst, cid, truth="emp", nov="knw", data=None, extra=""):
    ver = "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b26"
    mp = os.path.join(dst, "MANIFEST.json")
    if os.path.isfile(mp):
        m = json.loads(rd(dst, "MANIFEST.json")); ver = f'{m.get("composite","QWR:")}_b{m.get("build",26)}'
    body = (f"# {cid}\n\nформулировка: тест {cid}\nистина: {truth}\nновизна: {nov}\nметод: прогон\n"
            f"польза: active\nопора: abs\nпровенанс: черновик агента selftest {now()}\nверсия: {ver}\n")
    if truth == "hyp":
        body += "параметр: n\nэталон: e источник: s\nтест: 1e4\nпол: ссылка есть\nприз: инвариант ранг:высокий\nсмена предмета: нет\n"
    body += "\n## Самопроверка\n\nпроверено на сохранённых данных, нарушений нет\n\n## Допущения\n\nнет\n" + extra
    w(dst, f"fixrealm/cards/{cid}.md", body)
    dref = ""
    if data:
        w(dst, f"fixrealm/data/{cid}.tsv", data); dref = f"fixrealm/data/{cid}.tsv"
    row = f"{cid}\t{truth}\t{nov}\tтест {cid}\tпрогон\tfixrealm/cards/{cid}.md\t{dref}\t\tactive\t{ver}\t{now()}\tselftest\n"
    with open(os.path.join(dst, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f: f.write(row)
def green(name):
    d = mkrepo(name)
    mkcard(d, "A9700", truth="emp", nov="knw", data="x\ty\n1\t2\n")
    w(d, "fixrealm/JOURNAL.md", f"# JOURNAL\n\n{now()} этап фиксирован A9700\n")
    run(d, "report", "--role", "WRK", "--owner", "pa", "--task", "T9700", "--result", "тест",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ")
    return d
def gitinit(d, remote=None, commit=True):
    def g(*a): subprocess.run(["git", *a], cwd=d, capture_output=True, text=True)
    g("init", "-b", "main", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    if remote:
        subprocess.run(["git", "init", "--bare", "-q", remote]); g("remote", "add", "origin", remote)
    if commit:
        g("add", "-A"); g("commit", "-q", "-m", "base")
        if remote: g("push", "-q", "origin", "main")
    return g

S = []
def scenario(pid, name):
    def deco(fn): S.append((pid, name, fn)); return fn
    return deco

@scenario("P1-12", "дрейф кэша по содержимому карточек")
def _():
    d = mkrepo("p12"); mkcard(d, "A9600", data="x\ty\n1\t2\n")
    run(d, "index", "check")
    w(d, "fixrealm/cards/A9600.md", rd(d, "fixrealm/cards/A9600.md").replace("истина: emp", "истина: hyp") + "\n# правка\n")
    rc, out, err = run(d, "slice")
    dr = json.loads(out).get("drift", 0) if out.startswith("{") else -1
    return dr >= 1, f"drift={dr}"

@scenario("P1-13", "slice.ready исключает замороженные ветки")
def _():
    d = mkrepo("p13"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    run(d, "task", "new", "--id", "T9601", "--role", "PLN", "--owner", "pa", "--block", "A9601-A9610",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9601")
    run(d, "park", "set", "--branch", "B9601", "--reason", "тупик")
    rc, out, err = run(d, "slice")
    ready = json.loads(out).get("ready", []) if out.startswith("{") else ["T9601"]
    return "T9601" not in ready, f"ready={ready}"

@scenario("P1-14", "lint не падает IndexError на короткой строке INDEX")
def _():
    d = mkrepo("p14")
    w(d, "fixrealm/cards/A9602.md", "# A9602\n\nфраза: т\nистина: hyp\nновизна: unc\nпараметр: n\nэталон: e источник: s\nтест: 1e4\nпол: ссылка\nприз: инвариант ранг:высокий\nсмена предмета: нет\n")
    w(d, "fixrealm/data/V9602.md", "# V9602\ncid: A9602\nтело\n")
    with open(os.path.join(d, "fixrealm", "INDEX.tsv"), "a", encoding="utf-8") as f: f.write("A9602\thyp\tunc\n")
    rc, out, err = run(d, "lint")
    return rc == 1 and "колонки" in out and "Traceback" not in (out + err), (out + err)[:120]

@scenario("P1-15", "строка INDEX не 12 колонок отклонена")
def _():
    d = mkrepo("p15"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    rc, out, err = run(d, "index", "append", "--row", "A9603\temp\tknw", "--role", "PLN", "--owner", "pa")
    return rc == 1 and "12 колонок" in out, out

@scenario("P1-16", "lint ловит LaTeX и цикл DEPEND")
def _():
    d = mkrepo("p16"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    mkcard(d, "A9604", truth="hyp", nov="unc", extra="формула: $x^2$ + y\n")
    rc1, o1, _ = run(d, "lint")
    mkcard(d, "A9605", truth="hyp", nov="unc"); mkcard(d, "A9606", truth="hyp", nov="unc")
    run(d, "depend", "add", "--id", "A9605", "--base", "A9606", "--role", "PLN", "--owner", "pa", "--by", "pa")
    run(d, "depend", "add", "--id", "A9606", "--base", "A9605", "--role", "PLN", "--owner", "pa", "--by", "pa")
    rc2, o2, _ = run(d, "lint")
    return rc1 == 1 and "LaTeX" in o1 and rc2 == 1 and "цикл DEPEND" in o2, f"latex={o1[:40]} cyc={o2[:40]}"

@scenario("P1-17", "flow видит GOTO внутри IF")
def _():
    d = mkrepo("p17")
    w(d, "qwr/bot/mod/zztest.txt", "SUB X\nDIM x\nIF cond THEN GOTO NOWHERE\nRETURN\n")
    rc, out, err = run(d, "flow")
    return rc == 1 and "без метки" in out, out[:80]

@scenario("P1-18", "нулевая оценка и потолок выше жёсткого максимума отклонены")
def _():
    d = mkrepo("p18"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    rc1, o1, _ = run(d, "task", "new", "--id", "T9607", "--role", "PLN", "--owner", "pa", "--block", "A9607-A9610",
        "--cost", "0", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9607")
    rc2, o2, _ = run(d, "task", "new", "--id", "T9608", "--role", "PLN", "--owner", "pa", "--block", "A9608-A9610",
        "--cost", "1e6", "--ceiling", "1e30", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9608")
    return rc1 == 1 and rc2 == 1 and "жёсткого" in o2, f"{o1[:40]} | {o2[:40]}"

@scenario("P1-19", "отчёт: состояние/вердикт обязательны, причина<=10, exact с источником")
def _():
    d = mkrepo("p19")
    rc1, o1, _ = run(d, "report", "--role", "WRK", "--owner", "pa", "--task", "T1", "--result", "т")
    rc2, o2, _ = run(d, "report", "--role", "WRK", "--owner", "pa", "--task", "T1", "--result", "т",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--reason", "один два три четыре пять шесть семь восемь девять десять одиннадцать")
    rc3, o3, _ = run(d, "report", "--role", "WRK", "--owner", "pa", "--task", "T1", "--result", "т",
        "--state", "ЗЕЛЕНО", "--verdict", "ПУБЛИКОВАТЬ", "--exact", "100")
    return rc1 == 1 and "СОСТОЯНИЕ" in o1 and rc2 == 1 and "10 слов" in o2 and rc3 == 1 and "источник" in o3, f"{o1[:30]}|{o2[:30]}|{o3[:30]}"

@scenario("P1-20", "предметный бюджет не выше входа 18000")
def _():
    d = mkrepo("p20"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    run(d, "task", "new", "--id", "T9601", "--role", "PLN", "--owner", "pa", "--block", "A9601-A9610",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9601")
    run(d, "ceiling", "set", "--key", "tokens", "--value", "max", "--role", "PLN", "--owner", "pa")
    rc, out, err = run(d, "budget", "--task", "T9601")
    b = json.loads(out).get("budget", 999999) if out.startswith("{") else 999999
    return b <= 18000, f"budget={b}"

@scenario("P1-21", "ветка со статусом returned принимается")
def _():
    d = mkrepo("p21"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    rc, out, err = run(d, "branch", "new", "--point", "B9609", "--role", "PLN", "--owner", "pa",
        "--question", "q", "--status", "returned", "--by", "pa")
    return rc == 0, out

@scenario("P1-22", "свежий след по своей задаче + продление аренды")
def _():
    d = mkrepo("p22"); run(d, "claim", "--role", "PLN", "--owner", "pa")
    run(d, "task", "new", "--id", "T9601", "--role", "PLN", "--owner", "pa", "--block", "A9601-A9610",
        "--cost", "1e6", "--artifact", "a", "--accept", "b", "--question", "q", "--branch", "B9601")
    run(d, "release", "--role", "PLN", "--owner", "pa")
    w(d, "qwr/bot/a2a/tasks/T9608.tsv", "ts\towner\tstatus\tnote\n")
    with open(os.path.join(d, "qwr", "bot", "a2a", "tasks", "T9608.tsv"), "a", encoding="utf-8") as f:
        f.write(f"{now()}\tghost\twork\tслед на другой задаче\n")
    w(d, "qwr/bot/a2a/locks/T9601.json", json.dumps({"role": "WRK", "owner": "ghost", "task": "T9601", "epoch": 1, "born_at": oldts()}))
    rc1, o1, _ = run(d, "release", "--role", "WRK", "--owner", "me", "--task", "T9601", "--stale")
    w(d, "qwr/bot/a2a/locks/T9601.json", json.dumps({"role": "WRK", "owner": "me", "task": "T9601", "epoch": 2, "born_at": oldts()}))
    run(d, "task", "status", "--id", "T9601", "--status", "work", "--role", "WRK", "--owner", "me", "--note", "активность")
    lk = json.loads(rd(d, "qwr/bot/a2a/locks/T9601.json"))
    age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.strptime(lk["born_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)).total_seconds() / 60
    return rc1 == 0 and age < 1, f"release={rc1} age={age:.1f}"

@scenario("P1-23", "github: guard читает удалённый замок; release не-dict отказывает")
def _():
    STORE = {}
    def _sha(b): return hashlib.sha1(b).hexdigest()
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _s(self, c, o):
            b = json.dumps(o).encode(); self.send_response(c); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def _p(self):
            m = re.match(r"^/repos/[^/]+/[^/]+/contents/(.*)$", self.path); return m.group(1).rstrip("/") if m else None
        def do_GET(self):
            p = self._p()
            if p is None: return self._s(404, {})
            if p in STORE:
                e = STORE[p]; return self._s(200, {"name": p.split("/")[-1], "path": p, "sha": e["sha"],
                    "content": base64.b64encode(e["content"]).decode(), "encoding": "base64"})
            pref = p + "/"; seen = set(); out = []
            for k, v in STORE.items():
                if k.startswith(pref):
                    nm = k[len(pref):].split("/")[0]
                    if nm not in seen: seen.add(nm); out.append({"name": nm, "path": k, "type": "file", "sha": v["sha"]})
            return self._s(200, out) if out else self._s(404, {})
        def do_PUT(self):
            p = self._p(); n = int(self.headers.get("Content-Length", 0)); body = json.loads(self.rfile.read(n) or b"{}")
            raw = base64.b64decode(body.get("content", ""))
            if p in STORE:
                if body.get("sha") != STORE[p]["sha"]: return self._s(409, {})
                STORE[p] = {"content": raw, "sha": _sha(raw)}; return self._s(200, {"content": {"path": p, "sha": STORE[p]["sha"]}})
            STORE[p] = {"content": raw, "sha": _sha(raw)}; return self._s(201, {"content": {"path": p, "sha": STORE[p]["sha"]}})
        def do_DELETE(self):
            p = self._p(); n = int(self.headers.get("Content-Length", 0)); body = json.loads(self.rfile.read(n) or b"{}")
            if p not in STORE: return self._s(404, {})
            if body.get("sha") != STORE[p]["sha"]: return self._s(409, {})
            del STORE[p]; return self._s(200, {})
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    mock = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        d = mkrepo("p23"); env = mkenv(d, mock)
        rawx = json.dumps({"role": "PLN", "owner": "agentX", "task": "", "born_at": now(), "epoch": 1}).encode()
        STORE["qwr/bot/a2a/locks/PLN.json"] = {"content": rawx, "sha": _sha(rawx)}
        lp = os.path.join(d, "qwr", "bot", "a2a", "locks", "PLN.json")
        if os.path.isfile(lp): os.remove(lp)
        rc1, o1, _ = run(d, "guard", "--role", "PLN", "--owner", "agentX", "--paths", "fixrealm/INDEX.tsv",
            "--intent", "append", "--api", "github", env=env)
        STORE["qwr/bot/a2a/locks/IDE.json"] = {"content": b"[1,2,3]", "sha": _sha(b"[1,2,3]")}
        rc2, o2, _ = run(d, "release", "--role", "IDE", "--owner", "agentY", "--api", "github", env=env)
        return rc1 == 0 and rc2 == 1 and "не dict" in o2, f"guard={rc1} rel={o2[:40]}"
    finally:
        srv.shutdown()

@scenario("P1-24", "токен не в argv git (GIT_CONFIG env)")
def _():
    d = green("p24"); bare = os.path.join(TMP, "r24.git"); gitinit(d, bare)
    wrap = os.path.join(TMP, "wrap24"); os.makedirs(wrap, exist_ok=True)
    logf = os.path.join(TMP, "argv24.log"); realgit = shutil.which("git")
    w(wrap, "git", f"#!/bin/sh\necho \"$@\" >> {logf}\nexec {realgit} \"$@\"\n"); os.chmod(os.path.join(wrap, "git"), 0o755)
    tk = "ghp_" + "B" * 30; env = mkenv(d); env["PATH"] = wrap + os.pathsep + env.get("PATH", ""); env["QWR_TOKEN"] = tk
    run(d, "merge", "--remote", "origin", "--api", "github", env=env)
    log = open(logf, encoding="utf-8").read() if os.path.isfile(logf) else ""
    b64 = base64.b64encode(f"x-access-token:{tk}".encode()).decode()
    return b64 not in log and tk not in log, log[:80]

@scenario("P1-25", "исключение анализ-файла на unborn-ветке (git rm --cached)")
def _():
    # git 2.39 уже чинит reset HEAD на unborn; эмулируем старый git, где reset HEAD fatal.
    d = green("p25"); shutil.rmtree(os.path.join(d, ".git"), ignore_errors=True)
    bare = os.path.join(TMP, "r25.git"); gitinit(d, bare, commit=False)
    wrap = os.path.join(TMP, "wrap25"); os.makedirs(wrap, exist_ok=True); realgit = shutil.which("git")
    w(wrap, "git", f'#!/bin/sh\ncase "$*" in *"reset"*"HEAD"*) echo "fatal: Failed to resolve HEAD" >&2; exit 1;; esac\nexec {realgit} "$@"\n')
    os.chmod(os.path.join(wrap, "git"), 0o755)
    env = mkenv(d); env["PATH"] = wrap + os.pathsep + env.get("PATH", "")
    w(d, "QWR_v1.1_MONOLITH.md", "# НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ\n")
    subprocess.run(["git", "add", "-f", "QWR_v1.1_MONOLITH.md"], cwd=d, env=env, capture_output=True, text=True)
    run(d, "merge", "--remote", "origin", env=env)
    tr = subprocess.run(["git", "ls-files"], cwd=d, env=env, capture_output=True, text=True).stdout
    return "MONOLITH" not in tr, tr[:80]

@scenario("P1-26", "selftest SKIP c причиной на git<2.28")
def _():
    wrap = os.path.join(TMP, "wrap26"); os.makedirs(wrap, exist_ok=True); realgit = shutil.which("git")
    w(wrap, "git", f"#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then echo \"git version 2.20.0\"; exit 0; fi\n"
                   f"case \"$*\" in *\"init -b\"*) exit 1;; esac\nexec {realgit} \"$@\"\n")
    os.chmod(os.path.join(wrap, "git"), 0o755)
    env = dict(os.environ); env["PATH"] = wrap + os.pathsep + env.get("PATH", ""); env["QWR_NO_SELFTEST"] = "1"
    r = subprocess.run([sys.executable, os.path.join(ROOT, QWR), "selftest"], capture_output=True, text=True, env=env, cwd=ROOT)
    out = r.stdout + r.stderr
    return "SKIP" in out and "2.28" in out, out[-120:]

@scenario("P1-27", "словарь только предметный %s (слой %c не принимается)")
def _():
    d = mkrepo("p27"); w(d, "qwr/bot/dict/common.kv", "%c1 подсадка\n")
    rc, out, err = run(d, "dict", "load", "--codes", "%c1")
    return rc == 1 and "%c1" in out, out

def main():
    npass = nfail = 0
    for pid, name, fn in S:
        try: ok, detail = fn()
        except Exception as e: ok, detail = False, f"EXC {e}"
        print(f"{'PASS' if ok else 'FAIL'}\t{pid}\t{name}\t{detail}")
        npass += ok; nfail += (not ok)
    print(f"\nP1 NEGATIVE: PASS={npass} FAIL={nfail} (PASS=дефект закрыт)")
    shutil.rmtree(TMP, ignore_errors=True)
    return 0 if nfail == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
