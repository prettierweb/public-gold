"""Audit 6. Turns the 27 lookups into a page a stranger can read, and counts them.
Reads audits/06-failing-apartments/lookups.json, writes lookups.md next to it.
Check the quotes with: python scripts/audit_tools.py links audits/06-failing-apartments/lookups.json"""
import csv,datetime,json,re
from collections import Counter
from urllib.parse import urlparse
D="audits/06-failing-apartments/"
SITE={"rimarketplace.com":"Auction listing","wibw.com":"WIBW TV, Topeka","newsbreak.com":"News story on NewsBreak","bibbsheriff.us":"Bibb County Sheriff","kshb.com":"KSHB TV, Kansas City","data.wprdc.org":"City of Pittsburgh inspection records","actionnews5.com":"Action News 5, Memphis","yahoo.com":"Local news story on Yahoo","news.yahoo.com":"Local news story on Yahoo","wdam.com":"WDAM TV, Mississippi","ura.org":"Pittsburgh Urban Redevelopment Authority","kcur.org":"KCUR radio, Kansas City","taxcreditadvisor.com":"Tax Credit Advisor magazine","nashville-mdha.org":"Nashville housing agency","indyhousing.org":"Indianapolis Housing Agency newsletter","services.arcgis.com":"HUD map data","data.kcmo.org":"Kansas City public records","enclavesouth.com":"The new owners' website","kctv5.com":"KCTV, Kansas City","governor.ny.gov":"New York governor's office","kingstonhousing.org":"Kingston Housing Authority","hud.gov":"HUD's contract file","cot-wp-uploads.s3.us-east-1.amazonaws.com":"City of Topeka committee minutes","chestercity.com":"Report filed in court for the City of Chester","wgxa.tv":"WGXA TV, Macon","pgsapt.com":"The building's own website","data.seattle.gov":"City of Seattle rental records","grandforksherald.com":"Grand Forks Herald"}
SAY={"empty":"Nobody lives there, by the newest record we found.","empty, being renovated by new owners":"It was emptied and closed. New owners are fixing it up, and we found no sign that anyone lives there yet.","emptied, no recent news":"People were moved out. The newest story is more than a year old.","probably empty, no recent news":"The rent help ended and people had to go. Nobody has written what is there now.","renovated":"The work is finished.","old homes being replaced in stages":"New homes are going up on the same land.","sold, repairs unknown":"It has a new owner. We could not find out what was fixed.","court-ordered repairs, no recent news":"The city took the owner to court.","lived in, repairs unknown":"People were still living there when last reported.","probably open":"A record suggests it is running, but does not prove it.","could not tell":"Two searches found nothing recent."}
def day(s):
    m=re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)",s); return f"{datetime.date(*map(int,m.groups())):%B} {int(m[3])}, {m[1]}" if m else s
def title(n):
    n=n.title() if n.isupper() or n.split()[0].isupper() else n
    return re.sub(r"\bApts?\b\.?","Apartments",n).replace(" And "," and ").replace("Boscobel Heights AKA Cayce Place","Boscobel Heights, also called Cayce Place").replace("Iii","III").replace(" (HUD HAP)","")
def main():
    L=json.load(open(D+"lookups.json",encoding="utf8")); n=Counter(r["outcome"] for r in L); h=Counter()
    for r in L: h[r["outcome"]]+=r["homes"]
    for o in n: print(f"{n[o]:>3} properties {h[o]:>5} homes  {o}")
    gone=[r for r in L if r["outcome"].startswith(("empty","emptied","probably empty"))]; G=sum(r["homes"] for r in gone)
    print("empty, emptied or probably empty:",len(gone),"properties,",G,"homes | looked up twice:",sum(r["looks"]==2 for r in L),"of",len(L))
    active=sum(int(r["homes_active_contract"])>0 for r in csv.DictReader(open("data/clean/housing_past_due.csv",encoding="utf8")))
    o=[f"""# 27 apartment buildings failed badly. What happened to them?

*Looked up December 23, 2026. Part of a [draft audit](README.md). No outside expert has checked it. Records can be wrong or out of date, so if you know one of these places and we have it wrong, please [tell us](https://github.com/prettierweb/public-gold/issues).*

## Start here

Many Americans rent homes with help from the government. In some buildings the help is tied to the building itself: tenants pay part of the rent, and the government pays the owner the rest. The agency in charge is **HUD**, the [US Department of Housing and Urban Development](https://www.usa.gov/agencies/u-s-department-of-housing-and-urban-development).

In return, the homes have to be safe. HUD sends inspectors, who score each property from 0 to 100. **Below 60 is failing.** At 30 or below, HUD's rules automatically send the property to its [enforcement office for review](https://www.ecfr.gov/current/title-24/section-5.711). Any score under 80 means another inspection [in about a year](https://www.ecfr.gov/current/title-24/section-5.705).

We found {active} properties with a failing score more than 15 months old, no newer score, and a contract still marked "Active" in HUD's public file. These are the 27 with the lowest scores, **30 or below**. We looked up each one to see what happened to the building and the people in it.

**What we found:** six of the 27 were reported empty. Two more were emptied or told to empty, with no recent news. Some of those reports are a year old or more, and one of the six is being renovated. HUD's file still marks all {len(gone)} as active, with {G} homes under contract. Most of this rests on local news and city records, so treat it as leads, not proof.

**What that does not prove:** that HUD forgot them, or is still paying. HUD says its file ["does not purport to be complete"](https://www.hud.gov/hud-partners/multifamily-assist-section8-database). There are good reasons a contract can stay open after a building empties. [Here is what we found](why-active.md).

## All 27 at a glance

| Property | Where | Homes | Score | What happened |
|---|---|---|---|---|"""]
    slug=lambda r:re.sub(r"[^a-z0-9 -]","",f"{title(r['name'])}, {r['city']}, {r['state']}".lower()).replace(" ","-")
    cap=lambda s:s[0].upper()+s[1:]
    shown=lambda r:r.get("label") or cap(r["outcome"])
    o+=[f"| [{title(r['name'])}](#{slug(r)}) | {r['city']}, {r['state']} | {r['homes']} | {r['score']} | {shown(r)} |" for r in L]
    o+=["""
## Words you will see

- **Homes:** apartments covered by the government's contract. A property can have more.
- **Score of 0:** either the conditions were extremely bad, or the owner did not let inspectors in. HUD officials [said both happen](https://www.oversight.gov/sites/default/files/documents/reports/2026-08/2026-oe-0802_508.pdf). The public file does not say which.
- **Section 8:** the common name for most of this rent help. The [contract](https://www.hud.gov/hud-partners/multifamily-assist-section8-database) sets how many homes are covered and for how long.
- **Section 811:** a HUD program for people with disabilities. One of the 27, Shirley Bridge in Seattle, is under this [kind of contract](https://www.hud.gov/program_offices/housing/mfh/progdesc/disab811) and not Section 8.
- **Voucher:** rent help that belongs to the family, not the building. A family that qualifies can use it for another rental that the local housing agency approves, if the landlord [will take it](https://www.hud.gov/topics/housing_choice_voucher_program_section_8).
- **Condemned:** the city has said nobody may live there.
- **One look, two looks:** how many times we searched. On the second look, a new agent searched without seeing the first answer.
- **Could not tell:** we found nothing recent. That does not mean nothing happened.

The scores come from [HUD's list dated December 1, 2026](https://www.hud.gov/sites/default/files/Housing/documents/MF-Inspection-Report.pdf). It shows no newer score for any of these 27. A very recent inspection may not be on it yet.

# One by one
"""]
    for r in L:
        o+=[f"## {title(r['name'])}, {r['city']}, {r['state']}","",f"**{shown(r)}.** {r.get('say') or SAY[r['outcome']]}","",r["what_happened"],"",
            f"- **Size and score:** {r['homes']} homes. Scored {r['score']} out of 100. The score came out {day(r['failed_on'])}.",
            f"- **Where people went:** {'We could not find out' if r['where_people_went']=='Not found' else r['where_people_went'].rstrip('.')}.",f"- **What we are not sure about:** {r['not_sure_about']}",f"- **Checked:** {'two looks' if r['looks']==2 else 'one look'}."]
        if r["sources"]: o+=["","The proof, word for word:",""]
        o+=[f"- \"{s['quote'].strip(chr(34))}\" [{SITE[urlparse(s['url']).netloc.removeprefix('www.')]}, {day(s['date'])}]({s['url']})" for s in r["sources"]]+[""]
    open(D+"lookups.md","w",encoding="utf8",newline="\n").write("\n".join(o))
if __name__=="__main__": main()
