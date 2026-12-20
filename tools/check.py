#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Диагностика репозитория (Цикл 1). Только stdlib.
Запуск: python3 tools/check.py > data/check_report.txt
Нарушения — это данные, а не ошибка: скрипт всегда завершается успешно.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PREFIXES = ("ПР", "Л", "Н", "К", "Б", "Щ", "S", "Т")
NUM_RE = re.compile(r"(?<![A-Za-zА-Яа-яЁё])(ПР|Л|Н|К|Б|Щ|S|Т)\d+(?![0-9])")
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
    """Возвращает (fm_lines, has_opening)."""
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
    elif not fm and (not text.splitlines() or text.splitlines()[0].strip() != "---"):
        pass  # файл без front matter: поля не проверяем, только id по имени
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
        if fid and fid != base:
            add("A", r, "id ('%s') != имя файла ('%s')" % (fid, base))
    if len(base) > 17:
        add("A", r, "id длиннее 17 знаков (%d)" % len(base))
    # заголовки глубже ###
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
                for m in NUM_RE.finditer(ln):
                    nums[m.group(1)].setdefault(m.group(0), []).append((r, "heading:%d" % n))
        if mfile:
            head = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
            mh = NUM_RE.search(head)
            if mh and mh.group(0) != mfile.group(0):
                add("B", r, "номер в заголовке (%s) расходится с именем файла (%s)"
                    % (mh.group(0), mfile.group(0)))
    for pref, d in nums.items():
        for num, locs in sorted(d.items()):
            files = {l[0] for l in locs}
            if len(files) > 1:
                add("B", "(сводка)", "дубль номера %s в файлах: %s"
                    % (num, ", ".join(sorted(files))))
    return nums


W = os.path.join(ROOT, "more", "остальное", "токсикология", "алкоголь", "война")

# Номера карточек определяются по фактическим файлам/разделам (Цикл 2).
# Типы: id -> путь к носителю. Пустая строка пути => карточки нет.
CARD_SOURCES = {
    "Л": ("legends", r"(?:###|#+)\s*(?:⟨)?(Л\d+)(?:⟩)?"),   # файлы legends/Л*.md + заголовки
    "Т": ("DICT.md", r"\*\*(Т\d+)\."),
    "ПР": ("SCHEMA.md", r"^(ПР\d+)\."),
    "Щ": ("Щит v0.1.md", r"^#+\s*(Щ\d+)"),
    "К": ("Механизмы v0.1.md", r"^#+\s*(К\d+)"),
    "Б": ("Болезни v0.1.md", r"^#+\s*(Б\d+)"),
    "Н": ("drinks", r"^#+\s*(Н\d+)"),          # папки drinks/ нет -> пусто
    "S": ("SOURCES.md", r"(?m)^(S\d+)[.:]"),   # SOURCES.md нет -> пусто
}


def registry_known():
    """Номера карточек из фактических файлов-носителей."""
    known = {}
    for pref, (carrier, pat) in CARD_SOURCES.items():
        p = os.path.join(W, carrier)
        ids = set()
        if os.path.isdir(p):
            for fn in os.listdir(p):
                m = re.fullmatch(pref + r"\d+", os.path.splitext(fn)[0])
                if m:
                    ids.add(m.group(0))
        elif os.path.isfile(p):
            txt = open(p, encoding="utf-8", errors="replace").read()
            ids = set(re.findall(pat, txt))
        else:
            # носитель не создан: допустимы только одноимённые файлы в префиксной папке
            pass
        known[pref] = ids
    return known


def check_registry_tsv(known):
    """C4: структура data/*.tsv + отсылки ссылаются на реестр."""
    allids = set().union(*known.values()) if known else set()
    tsvs = ["INDEX.tsv", "cards.tsv", "links.tsv"]
    n = 0
    for fn in tsvs:
        p = os.path.join(ROOT, "data", fn)
        if not os.path.isfile(p):
            add("C", "data/" + fn, "реестр отсутствует")
            continue
        n += 1
        with open(p, encoding="utf-8", errors="replace") as fh:
            rows = [ln.rstrip("\n") for ln in fh]
        if not rows:
            add("C", "data/" + fn, "пустой файл")
            continue
        header = rows[0].split("\t")
        ncols = len(header)
        if "\t" not in rows[0]:
            add("C", "data/" + fn, "нет табуляции в заголовках")
        try:
            idcol = [i for i, h in enumerate(header) if h.strip().lower() == "id"][0]
        except IndexError:
            idcol = None
        seen = {}
        for ln_no, row in enumerate(rows[1:], 2):
            cells = row.split("\t")
            if len(cells) != ncols:
                add("C", "data/" + fn, "стр. %d: %d колонок вместо %d" % (ln_no, len(cells), ncols))
                continue
            if idcol is not None:
                vid = cells[idcol].strip()
                if not vid:
                    add("C", "data/" + fn, "стр. %d: пустой id" % ln_no)
                elif vid in seen:
                    add("C", "data/" + fn, "стр. %d: дубликат id '%s'" % (ln_no, vid))
                else:
                    seen[vid] = ln_no
            for ci, h in enumerate(header):
                if h.strip().lower() in ("path", "file"):
                    val = cells[ci].strip()
                    if val and not os.path.exists(os.path.join(ROOT, val)):
                        add("C", "data/" + fn, "стр. %d: путь не существует: %s" % (ln_no, val))
        if fn == "links.tsv":
            for ln_no, row in enumerate(rows[1:], 2):
                cells = row.split("\t")
                if len(cells) != ncols:
                    continue
                for cid in (cells[0].strip(), cells[1].strip()):
                    if cid and cid not in allids:
                        add("C", "data/links.tsv", "стр. %d: ссылка на отсутствующую карточку %s" % (ln_no, cid))
    return n


# ---------- C: ссылки и tsv ----------
def check_links(paths_with_text, known):
    for path, text in paths_with_text:
        r = rel(path)
        in_code = False
        for n, ln in enumerate(text.splitlines(), 1):
            if ln.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in NUM_RE.finditer(ln):
                tag = m.group(0)
                if tag not in known:
                    add("C", r, "стр. %d: отсылка на несуществующий номер %s" % (n, tag))


def check_tsv():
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

    nums = collect_numbers(texts)
    reg = registry_known()
    known = set().union(*reg.values()) if reg else set()
    check_links(texts, known)
    ntsv = check_tsv() + check_registry_tsv(reg)

    print("Отчёт диагностики: %s" % ROOT)
    print("Проверено .md: %d, .tsv: %d" % (len(texts), ntsv))
    groups = ["A", "B", "C", "D", "E"]
    counts = {g: 0 for g in groups}
    for g, _, _ in violations:
        counts[g] += 1
    for g in groups:
        print("--- Группа %s: %d ---" % (g, counts[g]))
        for gg, path, msg in violations:
            if gg == g:
                print("[%s] %s: %s" % (g, path, msg))
    print("Итого нарушений: %d" % len(violations))
    return 0


if __name__ == "__main__":
    sys.exit(main())
