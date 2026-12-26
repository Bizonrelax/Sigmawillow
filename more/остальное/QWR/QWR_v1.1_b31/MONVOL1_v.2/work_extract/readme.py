R='README.md'
s=open(R,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1, (old[:70], s.count(old))
    s=s.replace(old,new)

# Verification comments: full golden list + 167/groups (EN and RU)
rep("    python3 qwr/bot/bin/qwr.py selftest    # synthetic sandboxes, golden cases 8/11.7/12.7/17.12/19.5",
    "    python3 qwr/bot/bin/qwr.py selftest    # synthetic sandboxes, golden 8/11.7/12.7/17.12/19.5/25/26/27 (167 checks, A–G+P+Q+R+S+V)")
rep("    python3 qwr/bot/bin/qwr.py selftest    # синтетические песочницы, золотые 8/11.7/12.7/17.12/19.5",
    "    python3 qwr/bot/bin/qwr.py selftest    # синтетические песочницы, золотые 8/11.7/12.7/17.12/19.5/25/26/27 (167, A–G+P+Q+R+S+V)")

# out-of-delivery marks (Russian narratives)
rep("Негативные тесты `work/p1_negative.py`: 16/16 на новой",
    "Негативные тесты `work/p1_negative.py` (вне поставки): 16/16 на новой")
rep("Негативные `work/p2_negative.py`: 4/4 на b30, 0/4 на b29.",
    "Негативные `work/p2_negative.py` (вне поставки): 4/4 на b30, 0/4 на b29.")

# English parity sections before EN Verification
en_new = '''## P1 fixes (block 27)

Stage 3 (b29) closed P1-12…P1-27 in `qwr.py`: the drift cache covers card bodies; `slice.ready`
excludes parked branches; `lint` catches LaTeX, headings deeper than 3, indexed formulas, DEPEND
cycles, stale INDEX.md and missing Self-check, and survives short INDEX rows; `flow` sees GOTO/NEXT
inside IF; `task new` requires cost > 0 and ceiling <= ops_hard_max; `report` requires STATE and
VERDICT, reason <= 10 words, `--exact` only with `--source`; the subject budget is capped at input
18000; `branch` accepts returned and return from open/returned; fresh trace is per task, the lease
is renewed on activity; `guard` reads remote locks in github, `release` refuses a non-dict; the token
goes via GIT_CONFIG env (not git argv), analysis files are excluded with `git rm --cached`
(unborn-safe); selftest gives SKIP with a reason on git < 2.28; the dictionary is subject-only `%s`.
Negative tests `work/p1_negative.py` (not in the delivery): 16/16 on the new delivery, 0/16 on b28.
Permanent regression — selftest group Q.

## P2 fixes and handbook (block 28, stage 4)

Stage 4 (b30) closed P2-29…P2-36: lock-free readers `inbox read`, `task list`, `ledger show`,
`birth list`, `branch get`, `depend get` (P2-30); `INDEX.md`/`CEILING.md` are regenerated after
registry mutations (P2-32); `lint` names the defect «неполнота» (incompleteness), not «сирота»
(P2-33); `doctor`/`selftest --quiet` print only verdict/tally (P2-36); month-later reuse golden:
`prior` finds the card, `card-get` returns the full recipe (P2-34); the SELFTEST.md acceptance table
is honestly mapped to real golden group R (P2-29); new human file `qwr/HANDBOOK.md` — five-section
instruction + reference (P2-35). Negative tests `work/p2_negative.py` (not in the delivery):
4/4 on b30, 0/4 on b29. Permanent regression — selftest group R.

## Monolith part registry (stage 5)

After reviewing any MONVOL part the reviewing net (NS) gives the owner a **TDV** — a ready line for
the manual part registry (e.g. `REESTR_MONVOL.md`, not in the delivery). The tool builds it with
`vol log --file F --ns "NameNS"`: verifies integrity, keeps state in the sidecar
`qwr/bot/a2a/vol_registry.json` and prints a 6-field line (number, created, last checked, check
count, last changed, checked by) + sha256. The owner pastes the line into the registry-md by hand.
Large selftest groups moved to top-level defs; `tokens est` uses tiktoken when available (otherwise
an estimate). Regression — group S (167 PASS).

## Verification
'''
rep("## Verification\n", en_new)
open(R,'w',encoding='utf-8').write(s)
print("README ok", len(s.encode('utf-8')))
