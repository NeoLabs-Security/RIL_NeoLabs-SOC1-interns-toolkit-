"""Summarize native alert evidence for the registered VCC agent only."""
import json
from collections import Counter
from pathlib import Path
counts=Counter()
latest={}
p=Path("/var/ossec/logs/alerts/alerts.json")
with p.open() as f:
    for line in f:
        try: e=json.loads(line)
        except ValueError: continue
        if e.get("agent",{}).get("name")!="neolabs-capstone-vcc": continue
        r=e.get("rule",{})
        if "neolabs_capstone_fixture" in r.get("groups",[]): continue
        key=str(r.get("id",""))
        if key in ("550","554","553"): kind="native_fim"
        elif key=="5402": kind="native_sudo"
        elif "neolabs_capstone_file" in e.get("full_log",""): kind="scoped_audit"
        else: continue
        counts[kind]+=1
        latest[kind]={"timestamp":e.get("timestamp"),"alert_id":e.get("id"),"rule":key}
for k in ("native_fim","native_sudo","scoped_audit"):
    print(json.dumps({"category":k,"current_alert_file_count":counts[k],"latest":latest.get(k),"validated":counts[k]>0}))
