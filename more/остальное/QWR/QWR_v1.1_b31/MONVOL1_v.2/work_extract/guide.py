G='qwr/GUIDE.md'
s=open(G,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1, (old[:60], s.count(old))
    s=s.replace(old,new)
# K14: report synopsis flags
rep("    report --role R --owner O [--task T] [--result R] [--numbers N] [--shift S] [--state ЗЕЛЕНО|КРАСНО] [--verdict ...]",
    "    report --role R --owner O [--task T] [--result R] [--numbers N] [--shift S] [--state ЗЕЛЕНО|КРАСНО] [--verdict ...] [--reason R] [--exact --source S]")
# branch new: returned status (P1 narrative + contract)
rep("    branch new --point P [--card C] [--parent PP] --question Q [--status open|done|park|ref|ann] --by O",
    "    branch new --point P [--card C] [--parent PP] --question Q [--status open|done|park|ref|ann|returned] --by O")
# out-of-delivery marks
rep("`work/p1_negative.py`: 16/16 на b29, 0/16 на b28.",
    "`work/p1_negative.py` (вне поставки): 16/16 на b29, 0/16 на b28.")
rep("Негативные `work/p2_negative.py`: 4/4 на b30, 0/4 на b29.",
    "Негативные `work/p2_negative.py` (вне поставки): 4/4 на b30, 0/4 на b29.")
open(G,'w',encoding='utf-8').write(s)
print("GUIDE ok", len(s.encode('utf-8')))
