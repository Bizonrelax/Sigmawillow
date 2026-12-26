import re, hashlib, json, os
src = open('uploads/QWR_v1.1_MONVOL1.md', encoding='utf-8').read()
# find file markers and fenced bodies
pat = re.compile(r'### Файл `([^`]+)`\n```text\n(.*?)\n```', re.S)
files = {}
for m in pat.finditer(src):
    path, body = m.group(1), m.group(2) + '\n'
    files[path] = body
# composition table
tab = re.findall(r'^\| ([^|]+?) \| (\d+) \| ([0-9a-f]{64}) \| 1/1 \|$', src, re.M)
print("composition rows:", len(tab))
ok = True
for path, nbytes, sha in tab:
    body = files.get(path)
    if body is None:
        print("MISSING BODY:", path); ok=False; continue
    b = body.encode('utf-8')
    got_sha = hashlib.sha256(b).hexdigest()
    match = (len(b)==int(nbytes) and got_sha==sha)
    print(f"{path}: bytes={len(b)} (tab {nbytes}) sha_match={got_sha==sha} overall={match}")
    if not match: ok=False
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f: f.write(b)
print("ALL MATCH:", ok)
print("extracted:", list(files))
