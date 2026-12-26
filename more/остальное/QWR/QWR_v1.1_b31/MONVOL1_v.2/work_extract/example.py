H='qwr/HANDBOOK.md'
s=open(H,encoding='utf-8').read()
old='''## Сквозной пример

    init; doctor --quiet; manifest --build 30
    birth --owner a1 --role WRK
    claim --role WRK --owner a1
    need; slice                      # срез ≤1500 Б
    task new --id T1 --role WRK --owner a1 --block A100-A110 --cost 1e6 \\
             --artifact out.tsv --accept "сходится" --question "почему?" --branch B1
    card ...; index append --row "A100\\temp\\tknw\\t...\\t..."   # 12 колонок
    depend add --id A101 --base A100 --by a1 --role WRK --owner a1
    guard --role WRK --paths fixrealm/cards/A100.md --intent write   # 0 можно
    report --state done --verdict ЗЕЛЕНО --reason "проверено"
    cascade prf ...; index md
    release --role WRK --owner a1
    publish                          # через гейт
'''
assert s.count(old)==1, s.count(old)
new='''## Сквозной пример

Синтетический пример: PLN p1 создаёт задачи, WRK w1 исполняет и фиксирует emp,
CHK c1 (другой владелец) закрывает проверку письменным доказательством. Номера формата
A#### вне резерва A9001–A9099. Команды записи требуют --role/--owner и живой захват;
guard берёт задачу из замка. Карточки fixrealm — create_only (intent create); переход
emp→prf делает index append (гейт: proof + закрытая CHK другим агентом), cascade prf
пересчитывает опоры зависимых, истину не меняет.

    # владелец/EDT: каркас и сборка (один раз)
    init; doctor --quiet; manifest --build 31
    # PLN: задачи создаёт только PLN (create_only a2a/tasks/)
    birth --owner p1 --role PLN
    claim --role PLN --owner p1
    need --role PLN; slice
    task new --id T1 --role PLN --owner p1 --block A0100-A0110 --cost 1e6 \\
             --artifact data/D1.tsv --accept "тест сходится" --question "сходится ли?" --branch B1
    task new --id T2 --role PLN --owner p1 --block A0100-A0110 --cost 1e5 \\
             --artifact data/V1.md --accept "письменное доказательство" --question "верно ли A0100?"
    release --role PLN --owner p1
    # WRK: исполнение и фиксация emp; карточку fixrealm создаёт файлом через guard create
    birth --owner w1 --role WRK
    claim --role WRK --owner w1 --task T1
    need --role WRK; slice
    guard --role WRK --owner w1 --paths fixrealm/cards/A0100.md --intent create
    guard --role WRK --owner w1 --paths fixrealm/data/D1.tsv --intent create
    guard --role WRK --owner w1 --paths fixrealm/cards/A0101.md --intent create
    guard --role WRK --owner w1 --paths fixrealm/data/D2.tsv --intent create
    # агент пишет карточки (обе оси, метод, тест, рецепт, Самопроверка) и data файлами
    precheck --data fixrealm/data/D1.tsv --predicate <приёмка> --id A0100 --by w1
    depend add --id A0101 --base A0100 --by w1 --role WRK --owner w1   # ground cnd: опора emp
    index append --role WRK --owner w1 --row "A0100\\temp\\tknw\\tутверждение A0100\\tпрямой тест\\tcards/A0100.md\\tdata/D1.tsv\\tabs\\tlatent: база для обобщения\\tb31\\t2026-12-12T10:00\\tw1"
    index append --role WRK --owner w1 --row "A0101\\thyp\\tunc\\tследствие A0101\\tвывод из A0100\\tcards/A0101.md\\tdata/D2.tsv\\tcnd\\tlatent: уточнение\\tb31\\t2026-12-12T10:05\\tw1"
    journal --text "этап WRK: A0100 emp, A0101 hyp, тесты сошлись" --by w1 --role WRK --owner w1
    cost record --task T1 --ops 950000 --sec 100 --tokens 4000 --by w1 --role WRK --owner w1
    task status --id T1 --owner w1 --status done --note "emp зафиксирована" --role WRK
    release --role WRK --owner w1
    # CHK: другой владелец; закрытая проверка + data/V1.md обязательны для emp→prf
    birth --owner c1 --role CHK
    claim --role CHK --owner c1 --task T2
    need --role CHK; slice
    guard --role CHK --owner c1 --paths fixrealm/data/V1.md --intent create
    # агент пишет V1.md: непустое письменное доказательство, владелец c1 ≠ автор w1
    task status --id T2 --owner c1 --status done --note "доказательство V1.md" --role CHK
    index append --role CHK --owner c1 --row "A0100\\tprf\\tknw\\tутверждение A0100\\tпрямой тест\\tcards/A0100.md\\tdata/D1.tsv\\tabs\\tlatent: база для обобщения\\tb31\\t2026-12-12T11:00\\tc1"
    cascade --id A0100 --verdict prf --by c1 --role CHK --owner c1   # опоры: A0101 cnd→abs
    journal --text "CHK: V1.md, A0100 emp→prf, каскад опор" --by c1 --role CHK --owner c1
    index md
    lint
    report --role CHK --owner c1 --task T2 --result "A0100 prf, опора A0101 пересчитана" \\
           --state ЗЕЛЕНО --verdict ПУБЛИКОВАТЬ --reason "доказательство зафиксировано, проверка закрыта"
    release --role CHK --owner c1
    publish                          # гейт: отчёт+фиксация+Самопроверка+lint; local без PUSH OK
'''
s=s.replace(old,new)
open(H,'w',encoding='utf-8').write(s)
print("example replaced; new size", len(s.encode('utf-8')))
