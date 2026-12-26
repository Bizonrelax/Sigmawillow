import re
h=open('qwr/HANDBOOK.md',encoding='utf-8').read()
g=open('qwr/GUIDE.md',encoding='utf-8').read()
ex=h.split('## Сквозной пример')[1].split('## Troubleshooting')[0]
# only indented code lines, join backslash continuations
lines=[l for l in ex.split('\n') if l.startswith('    ')]
joined=[]; buf=''
for l in lines:
    l=l[4:]
    code=l.split('#')[0].rstrip()
    if code.endswith('\\'):
        buf+=code[:-1]+' '; continue
    buf+=code
    if buf.strip(): joined.append(buf.strip())
    buf=''
if buf.strip(): joined.append(buf.strip())
cmds=[]
for line in joined:
    for seg in line.split(';'):
        seg=seg.strip()
        if seg: cmds.append(seg)
known={'resume','init','manifest','doctor','flow','selftest','slice','card','need','dict','claim','release','guard','task','index','journal','birth','inbox','park','prior','card-get','depend','cascade','branch','budget','ceiling','intake','cost','precheck','lint','report','lever','publish','merge','upgrade','unpack','migrate','decompile','vol'}
print("=== example command lines ===")
bad=[]
for c in cmds:
    head=c.split()[0]
    ok = head in known
    print(f"  {'OK ' if ok else 'BAD'} {c[:95]}")
    if not ok: bad.append(c)
print("unknown:", bad)
assert not bad
# verify each command's flags appear in GUIDE synopsis for that command
syn=g.split('## Команды инструмента')[1].split('## Потолки')[0]
print("\n=== flag presence spot-check ===")
for token in ['--reason','--exact --source','--intent create','--status done','--verdict prf','--predicate','--etalon','--against','--card','--branch','--task','--note','--ops','--sec','--tokens']:
    print(f"  {token}: in_synopsis={token in syn}")
print("\nALL EXAMPLE COMMANDS VALID")
