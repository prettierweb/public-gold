import openpyxl,json,sys
from collections import defaultdict,Counter
D='data/'
def load(f,s,key):
    h=None;o=[]
    for r in openpyxl.load_workbook(D+f,data_only=True).worksheets[s].iter_rows(values_only=True):
        if h is None:
            if key in r:h=r
            else: 
                if any(r): print(f,[x for x in r if x][:3])
        elif r[0]:o.append(dict(zip(h,r)))
    return o
E=load('elig.xlsx',1,'SiteID');cep={(r['CE ID'],r['Site ID']) for r in load('cep27.xlsx',0,'CE ID')};p2={(r['CE ID'],r['Site ID']) for r in load('p227.xlsx',0,'CE ID')}
O={(r['ceid'],r['siteid']):r for r in json.load(open(D+'sites27.json'))}
C=defaultdict(list)
for r in json.load(open(D+'claims.json')):C[r['ceid'],r['siteid']].append(r)
n=lambda r,x:float(r.get(x) or 0)
print(len(E),len(cep),len(p2),len(O),len(C))
rows=[]
for r in E:
    k=(r['CEID'],r['SiteID'])
    if not isinstance(r['ISP'],(int,float)) or r['ISP']<62.5 or k in cep or k in p2:continue
    o=O.get(k,{});v=C.get(k,[]);L=sum(n(x,'lunchtotal') for x in v);fr=sum(n(x,'lunchservedfree') for x in v)
    a=[x for x in v if x['claimdate'][:7]=='2026-04'];a=a[0] if a else None
    rows.append(dict(k=k,ce=r['CEName'],s=r['SiteName'],t=r['TypeOfOrg'],e=r['Enrollment'],isp=r['ISP'],cur=r['Current Participant'],pr=o.get('lunchpricing','MISSING'),cepf=o.get('cep'),st=o.get('sitestatus'),L=L,free=fr/L if L else None,red=sum(n(x,'lunchservedredc') for x in v),paid=sum(n(x,'lunchservedpaid') for x in v),fe=100*n(a,'freeeligqty')/n(a,'enrollmentqty') if a and n(a,'enrollmentqty') else None,re=100*n(a,'redceligqty')/n(a,'enrollmentqty') if a and n(a,'enrollmentqty') else None))
def show(t,x):print(t,len(x),'schools',sum(r['e'] for r in x),'students',len({r['k'][0] for r in x}),'operators',dict(Counter(r['t'] for r in x)))
if __name__=='__main__':
    show('hi not cep/p2',rows);print(Counter((r['pr'],r['cepf']) for r in rows))
    B=[r for r in rows if r['pr'] in('Pricing','Reduced Charge Waived') and r['cepf']!='Y'];show('B-style',B)
    A=[r for r in rows if not r['cur'] and r['L'] and r['free']<.995];show('A-loose-ish',A)
    kb={r['k'] for r in B};ka={r['k'] for r in A}
    for r in rows:
        if (r['k'] in kb)!=(r['k'] in ka):print('DIFF','B' if r['k'] in kb else 'A',r)
    I=[r for r in rows if r['k'] in ka&kb];show('both',I)
    bad=[r for r in I if r['fe'] and r['isp']>r['fe']+.5];show('isp>free',bad);show('both minus bad',[r for r in I if r not in bad])
    print(Counter(r['ce'] for r in bad));
    for nme,_ in Counter(r['ce'] for r in I).most_common(50):
        z=[r for r in I if r['ce']==nme];y=[r for r in z if r['fe']]
        m=lambda f:round(sum(f(r) for r in y)/max(len(y),1),1)
        print(nme,len(z),sum(r['e'] for r in z),'ISP',m(lambda r:r['isp']),'free',m(lambda r:r['fe']),'free+red',m(lambda r:r['fe']+r['re']),'paidmeals',round(sum(r['paid'] for r in z)/sum(r['L'] for r in z),3))
    L=sum(r['L'] for r in I);print(L,sum(r['paid'] for r in I)/L,sum(r['red'] for r in I)/L)
