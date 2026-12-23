import re,glob
Q={'iogcc':["KCC staff chose wells that fall primarily within the Priority IB, IC, and Priority II rankings listed above","KCC staff will still pursue the plugging of any Priority IA wells that arise using existing state funds","Within 300' of public building/facility used by public on a recurring basis, or a residence","Well within 200 feet of occupied building or water supply well","Additional orphan wells, identified within an approximately half-mile radius of the priority well","Well located within city or town site limits","Fifteen states reported using a scoring tool to assign a numerical score for"],
'nm':["Within 300 ft of an occupied structure"],'cal':["Located within 3200 feet of a residence, school, or","Prioritizes wells located within 3,200 feet of a residence, school, and"],
'csr':["The Tiers were never intended to be fully determinative of which wells will be"],'exp':["majority of these wells are some of the highest-risk wells in the State, as they rank"],
'oig':["Prioritization of orphaned wells is based on each State’s policies and procedures","using IIJA funding to disadvantaged communities, States are not reporting this information either"],
'ks':["That each well received a prioritization rating"],'rrc':["Well located within city or town site limits"],'rff':["296 wells within 100 meters of residential properties"],
'g26':["To rank orphaned wells based on factors including"],'fy24':["44 percent of the 9,437 wells plugged"]}
for d,qs in Q.items():
    P=open(d+'.txt').read().split('\f')
    for q in qs:
        n=lambda s:re.sub(r'\s+',' ',s)
        print(d,[i+1 for i,p in enumerate(P) if q in n(p)],q[:60])
