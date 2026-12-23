import csv,sys
csv.field_size_limit(10**9)
for f in sys.argv[1:]:
    rows=[r for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='replace')) if 'LSC' in r.get('Measure Abbreviation','')]
    print(f,len(rows)); 
    if '2025' in f: print(list(rows[0]))
    u=[]
    for r in rows:
        k=[x for x in r if 'Rate Used' in x][0]
        try:v=float(r['State Rate'])
        except: continue
        if r[k].strip().lower().startswith('y'): u.append((v,r['State'],r['Population'],r['Methodology'],r['State-Specific Comments'][:600]))
    u.sort()
    print(len(u),'mean',sum(x[0] for x in u)/len(u), 'median',(sorted(x[0] for x in u)[(len(u)-1)//2]+sorted(x[0] for x in u)[len(u)//2])/2)
    for x in u:
        if u.index(x)<11 or x[1] in('Wisconsin','Maine','Indiana','Washington','Oklahoma','West Virginia'): print(x)
