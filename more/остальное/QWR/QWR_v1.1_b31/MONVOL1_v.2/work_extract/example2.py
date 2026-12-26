H='qwr/HANDBOOK.md'
s=open(H,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1, (old, s.count(old))
    s=s.replace(old,new)
rep('    task status --id T1 --owner w1 --status done --note "emp зафиксирована" --role WRK',
    '    task status --id T1 --role WRK --owner w1 --status done --note "emp зафиксирована"')
rep('    task status --id T2 --owner c1 --status done --note "доказательство V1.md" --role CHK',
    '    task status --id T2 --role CHK --owner c1 --status done --note "доказательство V1.md"')
rep('    precheck --data fixrealm/data/D1.tsv --predicate <приёмка> --id A0100 --by w1',
    '    precheck --data fixrealm/data/D1.tsv --predicate <приёмка> --id A0100 --by w1   # предикат из задачи; синтаксис — в коде')
open(H,'w',encoding='utf-8').write(s)
print("ok")
