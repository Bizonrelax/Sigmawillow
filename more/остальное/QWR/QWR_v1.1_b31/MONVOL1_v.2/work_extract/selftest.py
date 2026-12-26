S='SELFTEST.md'
s=open(S,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1, (old[:70], s.count(old))
    s=s.replace(old,new)

# K11: header stamp b30 -> b31 (composite); historical b28/b29/b30 in narrative untouched
rep("Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b30. Прогон синтетический:",
    "Композитная версия `QWR:ALV-1.1_PPV-1.1_TAV-1.1`, сборка b31. Прогон синтетический:")

# K13: block 0 row — honest coverage; docx policy note below the table
rep("    0     Word/docx запрещён, Markdown без LaTeX                  Q P1-16 LaTeX; R P2-33 lint «неполнота»            PASS",
    "    0     Markdown без LaTeX; docx запрещён политикой (см. ниже)  Q P1-16 LaTeX; R P2-33 lint «неполнота»            PASS")

# K12: acceptance rows 26 / 27 / stage 5 after block 25 row
rep("    25    части монолита: резка/проверка/сборка/нумерация/diff   V pack→join побайтно; V check; V отказы; V renumber     PASS\n",
    "    25    части монолита: резка/проверка/сборка/нумерация/diff   V pack→join побайтно; V check; V отказы; V renumber     PASS\n"
    "    26    гейты публикации/прав: отчёт, фиксация, CHK, матрица   P P0-1..11 гейт publish/merge; guard из замка         PASS\n"
    "    27    P1: lint/flow/report/branch/github/токен/SKIP          Q P1-12..27 (негативные, падают на b28)               PASS\n"
    "    эт.5  реестр частей vol log (ТДВ), учёт токенов              S vol log ТДВ; tokens est оценка                      PASS\n"
    "\n"
    "Блок 0: контрактом lint покрыты LaTeX/циклы/Самопроверка/INDEX.md; отдельной docx-проверки\n"
    "в контракте нет. Запрет Word/docx — политика заказчика (GUIDE); lint-пометка docx упомянута\n"
    "в GUIDE A0109 и требует подтверждения кодом. PASS относится к покрытой части (LaTeX, «неполнота»).\n")

# K12: golden block 27 section (composition of group Q), before sandbox groups
rep("\n## Группы песочниц\n",
    "\n### Блок 27 (P1 — линт, граф, отчёт, ветки, github)\n\n"
    "    кэш дрейфа по телам карточек; ready без замороженных веток; lint          PASS\n"
    "    (короткий INDEX/LaTeX/циклы); flow GOTO внутри IF; task cost>0/потолок;\n"
    "    report state/verdict/reason/source; бюджет<=18000; branch returned;\n"
    "    след по своей задаче + аренда; guard/release github; токен не в argv;\n"
    "    unborn git rm --cached; git<2.28 SKIP; словарь только %s\n"
    "    (негативные, обязаны падать на b28)\n"
    "\n## Группы песочниц\n")

# K16: group order A–G+P+Q+R+S+V — move V after S
vblock = ("    V  vol: pack→join обратимость, check, отказы на изменённом байте/пропуске,\n"
          "       повторная резка, renumber, diff, MONVOL карантин/.gitignore, unpack-совместимость\n")
rep(vblock, "")
rep("       вынесены в top-level def (cmd_selftest уменьшен, резка по def безопаснее).\n",
    "       вынесены в top-level def (cmd_selftest уменьшен, резка по def безопаснее).\n" + vblock)

# out-of-delivery marks
rep("Негативные work/p2_negative.py: 4/4 на b30, 0/4 на b29.",
    "Негативные work/p2_negative.py (вне поставки): 4/4 на b30, 0/4 на b29.")
rep("Негативные work/p2_negative.py падают на b29.",
    "Негативные work/p2_negative.py (вне поставки) падают на b29.")
open(S,'w',encoding='utf-8').write(s)
print("SELFTEST ok", len(s.encode('utf-8')))
