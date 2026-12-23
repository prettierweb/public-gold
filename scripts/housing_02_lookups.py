"""Audit 6. Turns the 27 lookups into a page people can read, and counts them.
Reads audits/06-failing-apartments/lookups.json, writes lookups.md next to it.
Check the quotes with: python scripts/audit_tools.py links audits/06-failing-apartments/lookups.json"""
import json
from collections import Counter
D="audits/06-failing-apartments/"
def main():
    L=json.load(open(D+"lookups.json",encoding="utf8")); n=Counter(r["outcome"] for r in L); h=Counter()
    for r in L: h[r["outcome"]]+=r["homes"]
    for o in n: print(f"{n[o]:>3} properties {h[o]:>5} homes  {o}")
    gone=[r for r in L if r["outcome"].startswith(("empty","emptied","probably empty"))]
    print("empty, emptied or probably empty:",len(gone),"properties,",sum(r["homes"] for r in gone),"homes | looked up twice:",sum(r["looks"]==2 for r in L),"of",len(L))
    o=["# What happened to the 27 lowest-scoring properties","",
       "*Looked up December 23, 2026. This is part of a [draft audit](README.md). No outside expert has checked it, and records can be wrong or out of date.*","",
       "These are the 27 of the 80 that scored 30 or lower. HUD's December 1, 2026 file lists every one as active, and [its score list](https://www.hud.gov/sites/default/files/Housing/documents/MF-Inspection-Report.pdf) shows no newer score for any of them. A very recent inspection may not be on that list yet.","",
       "**One look** means one agent searched. **Two looks** means a second agent searched without seeing the first answer. \"Could not tell\" means our searches found nothing recent. It does not mean nothing happened.",""]
    for r in L:
        o+=[f"## {r['name'].title() if r['name'].isupper() else r['name']}, {r['city']}, {r['state']}","",
            f"**{r['outcome'][0].upper()+r['outcome'][1:]}.** {r['homes']} homes in HUD's file. Scored {r['score']} on {r['failed_on']}. {'Two looks' if r['looks']==2 else 'One look'}.","",r["what_happened"],"",
            f"- **Where people went:** {r['where_people_went'].rstrip('.')}.",f"- **Not sure:** {r['not_sure_about']}"]
        o+=[f"- [{s['date']}]({s['url']}): \"{s['quote'].strip(chr(34))}\"" for s in r["sources"]]+[""]
    open(D+"lookups.md","w",encoding="utf8",newline="\n").write("\n".join(o))
if __name__=="__main__": main()
