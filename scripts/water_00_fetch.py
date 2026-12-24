"""Fetch EPA's full drinking water file, Oklahoma's plan and lists, and the map files, then list them in audits/04-upstream-water/sources.csv.
Stops if a file no longer matches its saved fingerprint. EPA's file will, every quarter: look at what moved, then add --accept."""
import os,sys,urllib.parse,audit_tools as T
D="https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/Working%20PPL%202027%20for%20"; Q="%20for%202nd%20Quarter%20SFY%202027%20for%20FACT.pdf"
# the 7 suppliers and the 29 systems that buy from them. water_06_oklahoma_gis.py stops if EPA's file gives a different set
IDS="OK1010304 OK1010319 OK1010412 OK1020515 OK1020609 OK1021410 OK1021417 OK1021607 OK3000303 OK3001214 OK3003903 OK3003908 OK3004006 OK3004903 OK3004907 OK3004920 OK3004939 OK3005102 OK3005105 OK3005106 OK3005107 OK3005118 OK3005119 OK3005122 OK3006106 OK3006107 OK3006108 OK3006109 OK3006115 OK3006402 OK3006403 OK3006408 OK3006410 OK3007306 OK3007351 OK3007415".split()
AREAS="https://services.arcgis.com/cJ9YHowT8TU7DUyn/arcgis/rest/services/Water_System_Boundaries/FeatureServer/0/query?"+urllib.parse.urlencode(dict(where="PWSID IN (%s)"%",".join(f"'{p}'" for p in IDS),outFields="PWSID,PWS_Name,Data_Provider_Type,Original_Data_Provider,Symbology_Field,Area_SqKM",returnGeometry="true",geometryPrecision=5,outSR=4326,f="geojson"))
F=[("data/raw/sdwa/SDWA_latest.zip","https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip","EPA drinking water systems, violations and supplier links. EPA replaces this file every quarter, so numbers will drift"),
("data/raw/water/ok_iup_2027.pdf","https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/DRAFT-IUP-SFY-2027.pdf","Oklahoma draft drinking water loan plan, state fiscal year 2027"),
("data/raw/water/ok_ppl_2026-11-05_general.pdf",D+"Base%20and%20IIJA%20General%20Supplemental"+Q,"Oklahoma working list of drinking water loan projects, printed November 5, 2026. The state page still labels it July 7, 2026"),
("data/raw/water/ok_ppl_2026-11-05_lead.pdf",D+"Lead%20Service%20Line%20Program"+Q,"Oklahoma working list for lead pipes, printed November 5, 2026"),
("data/raw/water/ok_ppl_2026-11-05_emerging.pdf",D+"Emerging%20Contaminants%20Program"+Q,"Oklahoma working list for emerging contaminants, printed November 5, 2026"),
("data/raw/water/ok_service_areas.geojson",AREAS,"EPA map of water system service areas, for the 7 suppliers and 29 buyers on our map"),
("data/raw/water/ok_census_places.txt","https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_place_40.txt","Census list of Oklahoma towns with coordinates, used only to check the map points")]
OUT="audits/04-upstream-water/sources.csv"; old=T.pinned(OUT); rows=[]
for p,u,w in F:
    if not T.have(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        if why:=T.curl(p,u,3600): sys.exit(f"FAILED {why} | {p} {u}")
    h=T.sha(p); rows.append(dict(file=p,url=u,sha256=h,retrieved=T.when(old,p,h,p),what_it_is=w))
T.pin(OUT,rows); print(len(rows),"files listed")
