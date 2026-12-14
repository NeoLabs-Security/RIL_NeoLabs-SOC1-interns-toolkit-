"""Read-only native alert coverage report; no synthetic fixtures scored."""
import argparse,json,re
from collections import Counter
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--file",default="/var/ossec/logs/alerts/alerts.json")
p.add_argument("--probe",help="Exact mentor test filename")
a=p.parse_args()
if a.probe and not re.fullmatch(r"phase6-check-[0-9]{8}T[0-9]{6}Z-[0-9]+\.txt",a.probe): p.error("Invalid mentor probe filename")
categories={"550":"fim_modified","554":"fim_added","553":"fim_deleted","5402":"sudo","110520":"scoped_audit","110521":"identity_config","110522":"service_config"}
counts=Counter(); latest={}; hits=set()
for line in Path(a.file).open():
    try: e=json.loads(line)
    except ValueError: continue
    if e.get("agent",{}).get("name")!="neolabs-capstone-vcc": continue
    r=e.get("rule",{})
    rid=str(r.get("id",""))
    if "neolabs_capstone_fixture" in r.get("groups",[]) or rid not in categories: continue
    k=categories[rid]
    counts[k]+=1
    latest[k]={"alert_id":e.get("id"),"timestamp":e.get("timestamp"),"rule":rid}
    if a.probe and (e.get("syscheck",{}).get("path","").endswith("/"+a.probe) or a.probe in e.get("full_log","")):
        hits.add(k)
for k in categories.values():
    print(json.dumps({"category":k,"count_in_selected_log":counts[k],"latest":latest.get(k),"observed":counts[k]>0}))
if a.probe:
    print(json.dumps({"probe":a.probe,"matched_categories":sorted(hits),"fim_pair_confirmed":{"fim_added","fim_modified"}<=hits,"audit_confirmed":"scoped_audit" in hits}))
    if not {"fim_added","fim_modified"}<=hits: raise SystemExit("Probe FIM evidence incomplete; wait for ingestion or check the selected log.")
print("Coverage report only: no proof of compromise, network periodicity or live C2.")
