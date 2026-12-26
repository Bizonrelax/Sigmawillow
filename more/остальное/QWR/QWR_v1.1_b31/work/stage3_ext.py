# -*- coding: utf-8 -*-
import ast, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "QWR_v1.1", "qwr", "bot", "bin", "qwr.py")
src = open(Q, encoding="utf-8").read()
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, f"{src.count(old)} != {n}: {old[:80]!r}"
    src = src.replace(old, new)

# ---- P1-23 в группе F (mock-API), перед srv.shutdown() ----
F23 = '''    # P1-23: guard читает удалённый замок (зеркала нет); release не-dict отказывает
    rawx = json.dumps({"role": "PLN", "owner": "agentX", "task": "", "born_at": now(), "epoch": 1}).encode()
    STORE["qwr/bot/a2a/locks/PLN.json"] = {"content": rawx, "sha": _sha(rawx)}
    _lpx = os.path.join(gh, "qwr", "bot", "a2a", "locks", "PLN.json")
    if os.path.isfile(_lpx): os.remove(_lpx)
    rc, out = run(gh, "guard", "--role", "PLN", "--owner", "agentX", "--paths", "fixrealm/INDEX.tsv",
        "--intent", "append", "--api", "github", env=genv)
    ck("P1-23 guard читает удалённый замок без зеркала", rc == 0, out)
    STORE["qwr/bot/a2a/locks/IDE.json"] = {"content": b"[1,2,3]", "sha": _sha(b"[1,2,3]")}
    rc, out = run(gh, "release", "--role", "IDE", "--owner", "agentY", "--api", "github", env=genv)
    ck("P1-23 release github не-dict отказывает", rc == 1 and "не dict" in out, out)
    srv.shutdown()'''
rep("    srv.shutdown()", F23)

# ---- P1-24 / P1-25 в git-блоке, после 22.5 ----
GIT2425 = '''        ck("22.5 монолит не коммитится (.gitignore)", "MONOLITH" not in tracked, "")
        # P1-24: токен не попадает в argv git (передаётся через GIT_CONFIG env)
        wrap = os.path.join(tmp, "binwrap"); os.makedirs(wrap, exist_ok=True)
        logf = os.path.join(tmp, "argv.log"); realgit = shutil.which("git")
        w(wrap, "git", f"#!/bin/sh\\necho \\"$@\\" >> {logf}\\nexec {realgit} \\"$@\\"\\n")
        os.chmod(os.path.join(wrap, "git"), 0o755)
        tk24 = "ghp_" + "B" * 30
        env24 = mkenv(dst); env24["PATH"] = wrap + os.pathsep + env24.get("PATH", ""); env24["QWR_TOKEN"] = tk24
        run(dst, "merge", "--remote", "origin", "--api", "github", env=env24)
        argvlog = open(logf, encoding="utf-8").read() if os.path.isfile(logf) else ""
        b6424 = base64.b64encode(f"x-access-token:{tk24}".encode()).decode()
        ck("P1-24 токен не в argv git (GIT_CONFIG env)", b6424 not in argvlog and tk24 not in argvlog, argvlog[:80])
        # P1-25: исключение анализ-файла на unborn-ветке (git rm --cached, не reset HEAD)
        ub = os.path.join(tmp, "unborn"); shutil.copytree(dst, ub)
        shutil.rmtree(os.path.join(ub, ".git"), ignore_errors=True)
        def gu(*args): subprocess.run(["git", *args], cwd=ub, capture_output=True, text=True)
        gu("init", "-b", "main", "-q"); gu("config", "user.email", "t@t"); gu("config", "user.name", "t")
        bare2 = os.path.join(tmp, "remote2.git"); subprocess.run(["git", "init", "--bare", "-q", bare2])
        gu("remote", "add", "origin", bare2)
        w(ub, "QWR_v1.1_MONOLITH.md", "# НЕ ДЛЯ ЗАГРУЗКИ В РЕПОЗИТОРИЙ\\n")
        gu("add", "-f", "QWR_v1.1_MONOLITH.md")
        run(ub, "merge", "--remote", "origin")
        tr_ub = subprocess.run(["git", "ls-files"], cwd=ub, capture_output=True, text=True).stdout
        ck("P1-25 исключение анализа на unborn-ветке (git rm --cached)", "MONOLITH" not in tr_ub, tr_ub[:80])
    else:'''
rep('''        ck("22.5 монолит не коммитится (.gitignore)", "MONOLITH" not in tracked, "")
    else:''', GIT2425)
rep('''        ck("22.5 монолит не коммитится (.gitignore)", True, f"SKIP: {git_reason}", skip=True)''',
'''        ck("22.5 монолит не коммитится (.gitignore)", True, f"SKIP: {git_reason}", skip=True)
        ck("P1-24 токен не в argv git (GIT_CONFIG env)", True, f"SKIP: {git_reason}", skip=True)
        ck("P1-25 исключение анализа на unborn-ветке (git rm --cached)", True, f"SKIP: {git_reason}", skip=True)''')

ast.parse(src)
open(Q, "w", encoding="utf-8").write(src)
print("stage3 ext (F/git) OK:", len(src.encode()))
