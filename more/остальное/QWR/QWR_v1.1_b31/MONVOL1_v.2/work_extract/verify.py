import re, hashlib
files = ['README.md','qwr/GUIDE.md','qwr/HANDBOOK.md','SELFTEST.md','.gitignore']
orig = {}
import subprocess
# re-extract originals from monolith for comparison
src = open('uploads/QWR_v1.1_MONVOL1.md', encoding='utf-8').read()
pat = re.compile(r'### Файл `([^`]+)`\n```text\n(.*?)\n```', re.S)
for m in pat.finditer(src):
    orig[m.group(1)] = m.group(2)+'\n'

print("=== sizes / sha256 / changed ===")
changed=[]
for f in files:
    b=open(f,'rb').read()
    ch = b != orig[f].encode('utf-8')
    print(f"{f}: bytes={len(b)} sha256={hashlib.sha256(b).hexdigest()} changed={ch}")
    if ch: changed.append(f)
print("changed:", changed)

print("\n=== residual stale checks ===")
for f in files:
    s=open(f,encoding='utf-8').read()
    for bad in ['165','иbootstrap','--state done','A100-A110','--role WRK --owner a1','state (open/returned/exhausted)']:
        if bad in s: print(f"  STALE {f}: {bad}")
    # secrets
    for sec in [r'ghp_[A-Za-z0-9]{20,}', r'github_pat_', r'-----BEGIN', r'QWR_TOKEN\s*=\s*\S+']:
        if re.search(sec, s): print(f"  SECRET? {f}: {sec}")
print("  (no output above = clean)")

print("\n=== group order / 167 consistency ===")
for f in files:
    s=open(f,encoding='utf-8').read()
    for m in re.finditer(r'.*(167|A–G\+|A-G\+|A–G \+).*', s):
        print(f"  {f}: {m.group(0).strip()[:110]}")

print("\n=== work/ and REESTR mentions (must be marked out-of-delivery) ===")
for f in files:
    s=open(f,encoding='utf-8').read()
    for i,line in enumerate(s.split('\n'),1):
        if 'work/' in line or 'REESTR' in line:
            marked = ('вне поставки' in line) or ('не входит' in line) or ('not in the delivery' in line) or ('../work/…' in line)
            print(f"  {f}:{i} marked={marked} :: {line.strip()[:100]}")

print("\n=== INDEX rows: 12 columns ===")
h=open('qwr/HANDBOOK.md',encoding='utf-8').read()
for m in re.finditer(r'--row "([^"]+)"', h):
    row=m.group(1)
    cols=row.split('\\t')
    print(f"  cols={len(cols)} :: {cols[0]} {cols[1]} {cols[2]} ... owner={cols[-1]}")
    assert len(cols)==12, "NOT 12"

print("\n=== example commands vs GUIDE synopsis ===")
g=open('qwr/GUIDE.md',encoding='utf-8').read()
syn=g.split('## Команды инструмента')[1].split('## Потолки')[0]
cmds=set()
for line in syn.split('\n'):
    line=line.strip()
    if not line or line.startswith('#'): continue
    # first token(s) = command name
    parts=line.split()
    if parts: cmds.add(parts[0])
    if len(parts)>1 and parts[0] in ('task','index','branch','depend','cost','vol','dict','ceiling','park','ledger','birth','inbox','card-get'):
        cmds.add(parts[0]+' '+parts[1].split('|')[0])
ex=h.split('## Сквозной пример')[1].split('## Troubleshooting')[0]
used=set()
for line in ex.split('\n'):
    line=line.strip()
    if not line or line.startswith('#'): continue
    line=line.split('#')[0].strip()
    if not line: continue
    for seg in line.split(';'):
        seg=seg.strip()
        if not seg: continue
        p=seg.split()
        used.add(p[0])
        if len(p)>1: used.add(p[0]+' '+p[1])
known={'resume','init','manifest','doctor','flow','selftest','slice','card','need','dict','claim','release','guard','task','index','journal','birth','inbox','park','prior','card-get','depend','cascade','branch','budget','ceiling','intake','cost','precheck','lint','report','lever','publish','merge','upgrade','unpack','migrate','decompile','vol'}
print("  commands used:", sorted(used))
unknown=[u for u in used if u.split()[0] not in known]
print("  unknown:", unknown)
assert not unknown

print("\n=== headings depth (new content) ===")
for f in files:
    s=open(f,encoding='utf-8').read()
    deep=[l for l in s.split('\n') if re.match(r'^#{4,}\s', l)]
    if deep: print(f"  DEEP {f}: {deep}")
print("  (none = ok)")

print("\n=== LaTeX in new content ===")
for f in files:
    s=open(f,encoding='utf-8').read()
    # only flag $...$ or \frac etc outside existing allowed mentions
    for m in re.finditer(r'\\frac|\$\$|\\\(', s):
        print(f"  {f}: {m.group(0)}")
print("  (none = ok)")

print("\n=== .gitignore unchanged ===")
print("  ", open('.gitignore','rb').read()==orig['.gitignore'].encode())

print("\n=== estimated part size after edits ===")
delta=sum(len(open(f,'rb').read())-len(orig[f].encode()) for f in files)
print("  original 111445 + delta", delta, "=", 111445+delta, "(limit 200000)")
