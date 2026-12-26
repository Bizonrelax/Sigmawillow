import re, sys, hashlib, os, json
src = open('uploads/QWR_v1.1_MONOLITH.md', encoding='utf-8').read()
pat = re.compile(r'^### Файл `([^`]+)`\n\n```(\w+)\n(.*?)\n```\n', re.S | re.M)
out = 'QWR_v1.1'
files = {}
for m in pat.finditer(src):
    path, lang, body = m.group(1), m.group(2), m.group(3)
    data = (body + '\n').encode('utf-8')
    files[path] = data
    dst = os.path.join(out, path)
    os.makedirs(os.path.dirname(dst) or out, exist_ok=True)
    open(dst, 'wb').write(data)
total = sum(len(v) for v in files.values())
print('files:', len(files), 'total bytes:', total)
for p, v in files.items():
    print(f'{len(v):8d}  {p}')
json.dump({p: hashlib.sha256(v).hexdigest() for p, v in files.items()}, open('work/base_sha.json','w'), indent=1)
