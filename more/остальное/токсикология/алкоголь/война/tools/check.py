#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Диагностика репозитория (Цикл 1; правка метода C — Цикл 2, по разрешению хозяина).
Только stdlib. Запуск: python3 tools/check.py > data/check_report.txt
Нарушения — это данные, а не ошибка: скрипт всегда завершается успешно.

C: карточка считается существующей, если номер объявлен в фактическом
носителе (строка определения/заголовок) ИЛИ является именем файла .md.
Форматы объявлений (из фактических файлов папки война/):
  ПР — SCHEMA.md: строки вида "ПРNN."
  Т  — DICT.md:   строки вида "**ТNN."
  Щ  — Щит v0.1.md: заголовки "### ЩN"
  К  — Механизмы v0.1.md: заголовки "### КN."
  Б  — Болезни v0.1.md: заголовки "### БN"
  Л  — файлы legends/ЛNNN.md
  Н  — файл(ы) drinks/НN.md или заголовки "НN" (носителя нет -> пусто)
  S  — SOURCES.md "SNN:" или файлы SNN.md (носителя нет -> пусто)
"""
import os
import sys
import re

_DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--root" in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index("--root") + 1])
else:
    ROOT = _DEFAULT_ROOT
W = ROOT

PREFIXES = ("ПР", "Л", "Н", "К", "Б", "Щ", "S", "Т")
NUM_RE = re.compile(r"(?<![A-Za-zА-Яа-яЁё])(ПР|Л|Н|К|Б|Щ|S|Т)\d+(?![0-9])")
TAG_RE = re.compile(r"^(ПР|Л|Н|К|Б|Щ|S|Т)\d+$")
FIELDS = ("id", "file", "etymology", "desc", "name", "F", "Q")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]")
RU_RE = re.compile(r"[а-яА-ЯёЁ]")

violations = []


def add(group, path, msg):
    violations.append((group, path, msg))


def rel(p):
    return os.path.relpath(p, ROOT)


def md_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for f in filenames:
            if f.endswith(".md"):
                out.append(os.path.join(dirpath, f))
    return sorted(out)


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as e:
        add("A", rel(p), "не читается: %s" % e)
        return None


def front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [], False
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], True
    return lines[1:], False


# ---------- A: структура ----------
def check_a(path, text):
    r = rel(path)
    base = os.path.splitext(os.path.basename(path))[0]
    fm, closed = front_matter(text)
    if not closed and fm:
        add("A", r, "front matter открыт '---', но нет закрывающего '---'")
    if closed:
        fields = {}
        for ln in fm:
            m = re.match(r"^([A-Za-z_]+)\s*:\s*(.*)$", ln)
            if m:
                fields.setdefault(m.group(1), m.group(2).strip())
        for f in FIELDS:
            if f not in fields:
                add("A", r, "front matter: нет поля '%s'" % f)
        fid = fields.get("id", "")
        if not fid and fields.get("file"):
            fid = os.path.splitext(os.path.basename(fields["file"]))[0]
        if fid and fid != base:
            add("A", r, "id ('%s') != имя файла ('%s')" % (fid, base))
    if len(base) > 17:
        add("A", r, "id длиннее 17 знаков (%d)" % len(base))
    in_code = False
    for n, ln in enumerate(text.splitlines(), 1):
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code and re.match(r"^#{4,}\s", ln):
            add("A", r, "стр. %d: заголовок глубже ###" % n)


# ---------- B: карточки ----------
def collect_numbers(paths_with_text):
    nums = {p: {} for p in PREFIXES}
    for path, text in paths_with_text:
        r = rel(path)
        base = os.path.splitext(os.path.basename(path))[0]
        mfile = re.fullmatch(r"(ПР|Л|Н|К|Б|Щ|S|Т)(\d+)", base)
        if mfile:
            nums[mfile.group(1)].setdefault(mfile.group(0), []).append((r, "file"))
        in_code = False
        for n, ln in enumerate(text.splitlines(), 1):
            if ln.strip().startswith("```"):
                in_code = not in_code
                continue
            if not in_code and ln.startswith("#"):
                # только заголовки-носители: ### К6. Название (номер + точка/пробел);
                # "### 6.1 ... (К8, К6)" — отсылка в реестре, не носитель
                hm = re.match(r"^#{1,3}\s+(?:[0-9][0-9.]*\s+)?(ПР|Л|Н|К|Б|Щ|S|Т)\d+[.\s]", ln)
                if not hm:
                    continue
                for m in NUM_RE.finditer(ln):
                    # "GVK-S2" и т.п. — чужой префикс, не карточка папки война/
                    s = m.start()
                    if s > 0 and (ln[s - 1].isalnum() or ln[s - 1] in "-_"):
                        continue
                    nums[m.group(1)].setdefault(m.group(0), []).append((r, "heading:%d" % n))
        if mfile:
            head = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
            mh = NUM_RE.search(head)
            if mh and mh.group(0) != mfile.group(0):
                add("B", r, "номер в заголовке (%s) расходится с именем файла (%s)"
                    % (mh.group(0), mfile.group(0)))
    for pref, d in nums.items():
        for num, locs in sorted(d.items()):
            carriers = [l[0] for l in locs if l[1] == "file"]
            files = {l[0] for l in locs}
            # номер в заголовке другого файла — это отсылка/реестр, если есть
            # единственный файл-носитель с таким именем
            if len(carriers) == 1 and all(l[1].startswith("heading") or l[1] == "file" for l in locs):
                files = set(carriers) | {l[0] for l in locs if l[1] == "file"}
                files = {f for f in files if f in carriers}
            if len(files) > 1:
                add("B", "(сводка)", "дубль номера %s в файлах: %s"
                    % (num, ", ".join(sorted(files))))
    return nums


# ---------- C: существующие карточки ----------
# (файл-носитель внутри W, регэксп строки определения)
DEF_SOURCES = [
    ("SCHEMA.md", re.compile(r"^(ПР\d+)\.")),
    ("DICT.md", re.compile(r"^\*\*(Т\d+)\.")),
    ("DICT.md", re.compile(r"\*\*(Т\d+)\.")),
    ("Щит.md", re.compile(r"^#+\s*(Щ\d+)")),
    ("Механизмы.md", re.compile(r"^#+\s*(К\d+)")),
    ("Болезни.md", re.compile(r"^#+\s*(Б\d+)")),
    ("Доказательства.md", re.compile(r"^\|\s*(S\d+)\s*\|")),
    ("Напитки v0.1.md", re.compile(r"^#+\s*(Н\d+)")),
]


RANGE_RE = re.compile(r"(ПР|Л|Н|К|Б|Щ|S|Т)(\d+)\s*[–—…-]\s*\1?(\d+)(?![0-9])")


def expand_ranges(text):
    out = set()
    for m in RANGE_RE.finditer(text):
        p = m.group(1)
        try:
            a, b = int(m.group(2)), int(m.group(3))
        except ValueError:
            continue
        w1, w2 = len(m.group(2)), len(m.group(3))
        w = max(w1, w2)
        for k in range(min(a, b), max(a, b) + 1):
            out.add("%s%0*d" % (p, w if w1 == w2 else w, k))
            out.add("%s%d" % (p, k))
    return out


def registry_known():
    """Номера карточек из фактических носителей + имена файлов-карточек."""
    known = set()
    # 1) имена файлов-карточек (везде в репо)
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for f in filenames:
            base = os.path.splitext(f)[0]
            if TAG_RE.fullmatch(base):
                known.add(base)
    # 2) диапазоны вида "Н01–Н40" в реестрах папки война/
    for dirpath, dirnames, filenames in os.walk(W):
        for f in filenames:
            if f.endswith(".md"):
                txt = read(os.path.join(dirpath, f))
                if txt:
                    known |= expand_ranges(txt)
    # 3) строки определений в носителях
    for fname, pat in DEF_SOURCES:
        p = os.path.join(W, fname)
        if os.path.isfile(p):
            txt = read(p)
            if txt:
                for ln in txt.splitlines():
                    m = pat.match(ln.strip())
                    if m:
                        known.add(m.group(1))
    return known


def check_links(paths_with_text, allids):
    for path, text in paths_with_text:
        r = rel(path)
        in_code = False
        for n, ln in enumerate(text.splitlines(), 1):
            if ln.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            ln_noranges = RANGE_RE.sub("", ln)
            for m in NUM_RE.finditer(ln_noranges):
                tag = m.group(0)
                # "GVK-S2" и т.п. — чужой префикс, не отсылка на карточку война/
                s = m.start()
                if s > 0 and (ln[s - 1].isalnum() or ln[s - 1] in "-_"):
                    continue
                if tag not in allids:
                    add("C", r, "стр. %d: отсылка на несуществующий номер %s" % (n, tag))


def check_tsv(allids):
    data_dir = os.path.join(ROOT, "data")
    if not os.path.isdir(data_dir):
        return 0
    tsvs = [f for f in sorted(os.listdir(data_dir)) if f.endswith(".tsv")]
    for fn in tsvs:
        p = os.path.join(data_dir, fn)
        r = rel(p)
        with open(p, encoding="utf-8", errors="replace") as fh:
            rows = [ln.rstrip("\n").rstrip("\r") for ln in fh]
        if not rows:
            add("C", r, "пустой файл")
            continue
        header = rows[0].split("\t")
        ncols = len(header)
        if "\t" not in rows[0]:
            add("C", r, "нет табуляции в первой строке (заголовки)")
        try:
            idcol = [i for i, h in enumerate(header) if h.strip().lower() == "id"][0]
        except IndexError:
            idcol = 0
            add("C", r, "нет колонки 'id', используется первая")
        pathcols = [i for i, h in enumerate(header)
                    if h.strip().lower() in ("path", "file", "файл", "путь")]
        ids = {}
        for n, row in enumerate(rows[1:], 2):
            cells = row.split("\t")
            if len(cells) != ncols:
                add("C", r, "стр. %d: %d колонок вместо %d" % (n, len(cells), ncols))
                continue
            vid = cells[idcol].strip()
            if not vid:
                add("C", r, "стр. %d: пустой id" % n)
            elif vid in ids:
                add("C", r, "стр. %d: дубликат id '%s' (первый: стр. %d)" % (n, vid, ids[vid]))
            else:
                ids[vid] = n
            for ci in pathcols:
                val = cells[ci].strip()
                if val and not os.path.exists(os.path.join(ROOT, val)):
                    add("C", r, "стр. %d: путь не существует: %s" % (n, val))
        if fn == "links.tsv" and "from_id" in header and "to_id" in header:
            c1, c2 = header.index("from_id"), header.index("to_id")
            for n, row in enumerate(rows[1:], 2):
                cells = row.split("\t")
                if len(cells) != ncols:
                    continue
                for ci in (c1, c2):
                    cid = cells[ci].strip()
                    if cid and cid not in allids:
                        add("C", r, "стр. %d: ссылка на отсутствующую карточку %s" % (n, cid))
    return len(tsvs)


# ---------- D: заглушки ----------
def check_d(path, text):
    r = rel(path)
    for n, ln in enumerate(text.splitlines(), 1):
        if "Unknown Journal" in ln:
            add("D", r, "стр. %d: заглушка 'Unknown Journal'" % n)
        if "Unknown Author" in ln:
            add("D", r, "стр. %d: заглушка 'Unknown Author'" % n)
        m = re.search(r"\[\[\d+\]\]", ln)
        if m:
            add("D", r, "стр. %d: [[цифры]] (%s)" % (n, m.group(0)))
        if RU_RE.search(ln) and CJK_RE.search(ln):
            add("D", r, "стр. %d: CJK-символы в русском тексте" % n)


# ---------- E: статусы ----------
def check_e(path, text):
    r = rel(path)
    if "⟨" not in text:
        return
    if re.search(r"статус[^\n]*проверено", text, re.IGNORECASE):
        add("E", r, "есть ⟨…⟩, но статус указан «проверено»")


def main():
    paths = md_files()
    texts = []
    for p in paths:
        t = read(p)
        if t is not None:
            texts.append((p, t))

    for p, t in texts:
        check_a(p, t)
        check_d(p, t)
        check_e(p, t)

    collect_numbers(texts)
    allids = registry_known()
    check_links(texts, allids)
    ntsv = check_tsv(allids)

    print("Отчёт диагностики: %s" % ROOT)
    print("Корень сканирования (область): %s | Метод C: резолв по заголовкам в .md-файлах, включая монолиты; не по cards.tsv" % ROOT)
    print("Проверено .md: %d, .tsv: %d, карточек в реестре: %d"
          % (len(texts), ntsv, len(allids)))
    groups = ["A", "B", "C", "D", "E"]
    counts = {g: 0 for g in groups}
    for g, _, _ in violations:
        counts[g] += 1
    print("Итого нарушений: %d" % sum(counts.values()))
    for g in groups:
        print("--- Группа %s: %d ---" % (g, counts[g]))
        for gg, path, msg in violations:
            if gg == g:
                print("[%s] %s: %s" % (g, path, msg))


if __name__ == "__main__":
    main()
