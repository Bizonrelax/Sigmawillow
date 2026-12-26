    # --- group V: vol — части монолита (блок 25, этап 1) ---
    vp = mkrepo("volpack"); run(vp, "init"); run(vp, "manifest", "--build", "26")
    pdir = os.path.join(tmp, "vol_parts")
    rc, out = run(vp, "vol", "pack", "--out", pdir)
    ck("V pack собран", rc == 0 and "PACK OK" in out, (out.splitlines() or [""])[0])
    pnames = sorted((f for f in os.listdir(pdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(pdir) else []
    okc, detc = True, []
    for f in pnames:
        sz = os.path.getsize(os.path.join(pdir, f))
        rc2, out2 = run(vp, "vol", "check", "--file", os.path.join(pdir, f))
        okc = okc and rc2 == 0 and sz <= 200000
        if rc2 != 0 or sz > 200000: detc.append(f + ": " + (out2.splitlines() or [""])[0])
    ck("V каждая часть <=200000, check OK (паспорт, sha, ast.parse)", okc, "; ".join(detc[:2]))
    jdir = os.path.join(tmp, "vol_joined")
    rc, out = run(vp, "vol", "join", "--dir", pdir, "--out", jdir)
    same = rc == 0 and "JOIN OK" in out
    for rel in EXPECTED_FILES:
        fp = os.path.join(jdir, rel)
        same = same and os.path.isfile(fp) and open(os.path.join(vp, rel), "rb").read() == open(fp, "rb").read()
    ck("V pack→join побайтно, sha256 каждого файла", same, (out.splitlines() or [""])[0])
    # изменённый байт во фрагменте -> join отказывает с именем файла
    tdir = os.path.join(tmp, "vol_tamper")
    if os.path.isdir(pdir): shutil.copytree(pdir, tdir)
    for f in pnames:
        txt = rd(tdir, f)
        if "protocol tools" in txt:
            w(tdir, f, txt.replace("protocol tools", "protocol toolz", 1)); break
    rc, out = run(vp, "vol", "join", "--dir", tdir, "--out", os.path.join(tmp, "vol_j2"))
    ck("V изменённый байт: join отказывает с именем файла", rc == 1 and "qwr/bot/bin/qwr.py" in out, (out.splitlines() or [""])[0])
    # пропущенный фрагмент (удалена последняя часть) -> join отказывает
    mdir = os.path.join(tmp, "vol_missing")
    if os.path.isdir(pdir): shutil.copytree(pdir, mdir)
    os.remove(os.path.join(mdir, pnames[-1]))
    rc, out = run(vp, "vol", "join", "--dir", mdir, "--out", os.path.join(tmp, "vol_j3"))
    ck("V пропущенный фрагмент: join отказывает", rc == 1 and "qwr.py" in out, (out.splitlines() or [""])[0])
    # часть выше предела -> check отказывает; повторная резка мельче валидна и побайтна
    odir = os.path.join(tmp, "vol_over")
    if os.path.isdir(pdir): shutil.copytree(pdir, odir)
    if pnames: w(odir, pnames[0], rd(odir, pnames[0]) + "\n" + "филлер " * 20000 + "\n")
    rc, out = run(vp, "vol", "check", "--file", os.path.join(odir, pnames[0]))
    ck("V часть выше предела: check отказывает", rc == 1 and "предел" in out, (out.splitlines() or [""])[0])
    sdir = os.path.join(tmp, "vol_small")
    rc, out = run(vp, "vol", "pack", "--out", sdir, "--target", "100000", "--max-bytes", "120000")
    snames = sorted((f for f in os.listdir(sdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(sdir) else []
    oks = rc == 0 and len(snames) > len(pnames)
    for f in snames:
        rc2, _ = run(vp, "vol", "check", "--file", os.path.join(sdir, f)); oks = oks and rc2 == 0
    jdir2 = os.path.join(tmp, "vol_joined2")
    rc, out = run(vp, "vol", "join", "--dir", sdir, "--out", jdir2)
    same2 = rc == 0
    for rel in EXPECTED_FILES:
        fp = os.path.join(jdir2, rel)
        same2 = same2 and os.path.isfile(fp) and open(os.path.join(vp, rel), "rb").read() == open(fp, "rb").read()
    ck("V повторная резка мельче: части валидны, сборка побайтна", oks and same2, (out.splitlines() or [""])[0])
    # renumber: имена после дробления нейросетью (3-1/3-2) со старыми номерами -> сквозная нумерация
    rdir = os.path.join(tmp, "vol_renum")
    if os.path.isdir(sdir): shutil.copytree(sdir, rdir)
    if len(snames) >= 4:
        os.rename(os.path.join(rdir, snames[2]), os.path.join(rdir, "QWR_v1.1_MONVOL3-1.md"))
        os.rename(os.path.join(rdir, snames[3]), os.path.join(rdir, "QWR_v1.1_MONVOL3-2.md"))
    rc, out = run(vp, "vol", "renumber", "--dir", rdir)
    rnames = sorted((f for f in os.listdir(rdir) if VOL_NAME_RE.match(f)),
                    key=lambda f: int(VOL_NAME_RE.match(f).group(1))) if os.path.isdir(rdir) else []
    okr = rc == 0 and rnames == [f"QWR_v1.1_MONVOL{i}.md" for i in range(1, len(snames) + 1)]
    for f in rnames:
        rc2, _ = run(vp, "vol", "check", "--file", os.path.join(rdir, f)); okr = okr and rc2 == 0
    rc, out = run(vp, "vol", "join", "--dir", rdir, "--out", os.path.join(tmp, "vol_j4"))
    ck("V renumber после дробления: нумерация, check+join OK", okr and rc == 0, (out.splitlines() or [""])[0])
    # diff двух поставок через части
    vp2 = mkrepo("volpack2"); run(vp2, "init"); run(vp2, "manifest", "--build", "26")
    w(vp2, "README.md", rd(vp2, "README.md") + "\nдобавлена строка для diff\n")
    pdir2 = os.path.join(tmp, "vol_parts2")
    run(vp2, "vol", "pack", "--out", pdir2)
    rc, out = run(vp, "vol", "diff", "--old", pdir, "--new", pdir2)
    ck("V diff частей: изменённый файл назван", rc == 0 and "README.md" in out and "ИЗМЕНЁН" in out, (out.splitlines() or [""])[0])
    # MONVOL карантинится upgrade и не коммитится
    w(vp, "QWR_v1.1_MONVOL1.md", "# часть для анализа\n")
    w(vp, "sub/QWR_v1.1_MONVOL9.md", "# часть в подпапке\n")
    rc, out = run(vp, "upgrade", "--by", "selftest")
    gi = rd(vp, ".gitignore")
    quar = os.path.join(vp, "qwr", "quarantine")
    qok = rc == 0 and "*MONVOL*.md" in gi and not os.path.isfile(os.path.join(vp, "QWR_v1.1_MONVOL1.md")) \
          and os.path.isdir(quar) and any("MONVOL1" in f for f in os.listdir(quar)) \
          and any("MONVOL9" in f for f in os.listdir(quar))
    ck("V upgrade карантинит MONVOL как MONOLITH", qok, (out.splitlines() or [""])[0])
    w(vp, "QWR_v1.1_MONVOL2.md", "# свежая часть для проверки ignore\n")
    if has_git:
        subprocess.run(["git", "init", "-q"], cwd=vp, capture_output=True, text=True)
        subprocess.run(["git", "add", "-A"], cwd=vp, capture_output=True, text=True)
        tracked = subprocess.run(["git", "ls-files"], cwd=vp, capture_output=True, text=True).stdout
        ck("V MONVOL не коммитится (.gitignore)", "MONVOL" not in tracked, "")
    else:
        ck("V MONVOL не коммитится (.gitignore)", True, "SKIP: git отсутствует", skip=True)
    # unpack обратно совместим с монолитом без фрагментов
    mono = "# QWR monolith (vol compat)\n\n"
    for rel in EXPECTED_FILES:
        body = rd(vp, rel)
        if not body: continue
        lang = "python" if rel.endswith(".py") else "text"
        mono += "### Файл `" + rel + "`\n\n" + FENCE + lang + "\n" + body + FENCE + "\n\n"
    only2 = os.path.join(tmp, "only2"); os.makedirs(os.path.join(only2, "qwr", "bot", "bin"))
    shutil.copyfile(os.path.join(vp, "qwr", "bot", "bin", "qwr.py"), os.path.join(only2, "qwr", "bot", "bin", "qwr.py"))
    w(only2, "QWR_MONOLITH.md", mono)
    rc, out = run(only2, "unpack", "--file", "QWR_MONOLITH.md")
    ck("V unpack совместим с монолитом без фрагментов", rc == 0 and "UNPACK OK" in out, (out.splitlines() or [""])[0])
    # pack отказывает на файле с неверным хвостом
    w(vp2, ".gitignore", rd(vp2, ".gitignore") + "\n")
    rc, out = run(vp2, "vol", "pack", "--out", os.path.join(tmp, "vol_bad"))
    ck("V pack отказ: хвост не ровно один \\n", rc == 1 and ".gitignore" in out, (out.splitlines() or [""])[0])
    # check отказывает на секрете в теле
    secdir = os.path.join(tmp, "vol_sec")
    if os.path.isdir(pdir): shutil.copytree(pdir, secdir)
    fake = "ghp_" + "a1" * 15
    if pnames and os.path.isdir(secdir):
        txt = rd(secdir, pnames[0]); i = txt.find(FENCE + "text\n") + len(FENCE) + 5
        w(secdir, pnames[0], txt[:i] + fake + " " + txt[i:])
    rc, out = run(vp, "vol", "check", "--file", os.path.join(secdir, pnames[0]))
    ck("V check отказ: секрет в теле", rc == 1 and "секрет" in out, (out.splitlines() or [""])[0])
