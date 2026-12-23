import csv,sys
csv.field_size_limit(10**9)
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig',errors='replace')):
    if 'LSC' in r['Measure Abbreviation'] and r['State'] in('Montana','Nevada','South Dakota','North Dakota','Alaska','Idaho','Utah','Indiana','West Virginia'): print(r['State'],'|',r['Population'],'|',r['Methodology'],r['Denominator'],r['State Rate'],r['Rate Used in Calculating State Mean and Median'],'|',r['State-Specific Comments'][:500]);
print(r['Rate Definition'],r['Source'])
