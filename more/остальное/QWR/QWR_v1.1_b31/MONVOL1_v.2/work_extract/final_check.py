import re, hashlib
ret=open('QWR_v1.1_MONVOL1_RETURN.md',encoding='utf-8').read()
# extract bodies from RETURN
pat=re.compile(r'### Файл `([^`]+)`\n```text\n(.*?)\n```', re.S)
bodies={m.group(1):m.group(2)+'\n' for m in pat.finditer(ret)}
print("=== RETURN markers/fences ===")
print("  markers '### Файл':", ret.count('### Файл `'))
print("  ```text opens:", ret.count('```text'))
print("  total ``` fences:", ret.count('```'), "(must be even)")
assert ret.count('```')%2==0
changed=['README.md','qwr/GUIDE.md','qwr/HANDBOOK.md','SELFTEST.md']
print("=== RETURN bodies byte-equal to disk files ===")
for f in changed:
    disk=open(f,encoding='utf-8').read()
    eq = bodies.get(f)==disk
    print(f"  {f}: present={f in bodies} equal={eq}")
    assert eq, f
assert set(bodies)==set(changed), bodies.keys()
print("  .gitignore in RETURN (should be False):", '.gitignore' in bodies)

print("=== OTCHET sanity ===")
ot=open('QWR_v1.1_MONVOL1_OTCHET.md',encoding='utf-8').read()
print("  stray {task}/{tbl}:", '{task}' in ot, '{tbl}' in ot)
print("  has hash table rows:", all(hashlib.sha256(open(f,'rb').read()).hexdigest() in ot for f in changed))
print("  'вне поставки' mentions:", ot.count('вне поставки'))
print("  headings deeper than ###:", [l for l in ot.split('\n') if re.match(r'^#{4,}\s',l)])

print("=== monolith passport/footer untouched ===")
mono=open('uploads/QWR_v1.1_MONVOL1.md',encoding='utf-8').read()
print("  monolith bytes (unchanged upload):", len(mono.encode('utf-8')))
print("  footer composite b31 present:", '"composite": "QWR:ALV-1.1_PPV-1.1_TAV-1.1_b31"' in mono)
print("  passport selftest(165) still present (NOT edited, report-only):", 'A–G+V+P+Q+R (165)' in mono)

print("=== secrets scan across deliverables ===")
import glob
for f in changed+['QWR_v1.1_MONVOL1_RETURN.md','QWR_v1.1_MONVOL1_OTCHET.md','.gitignore']:
    s=open(f,encoding='utf-8').read()
    hits=re.findall(r'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|QWR_TOKEN\s*=\s*\S+', s)
    if hits: print("  SECRET", f, hits)
print("  (no SECRET lines = clean)")

print("=== final deliverable sizes ===")
import os
for f in changed+['QWR_v1.1_MONVOL1_RETURN.md','QWR_v1.1_MONVOL1_OTCHET.md']:
    print(f"  {f}: {os.path.getsize(f)} B")
print("ALL FINAL CHECKS PASSED")
