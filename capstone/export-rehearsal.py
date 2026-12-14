#!/usr/bin/env python3
"""Export minimal native FIM evidence for a mentor-approved rehearsal."""
import argparse, json, re, sys
from pathlib import Path
from datetime import datetime
PROBE=re.compile(r"phase6-check-[0-9]{8}T[0-9]{6}Z-[0-9]+\.txt")
ID=re.compile(r"[0-9]+\.[0-9]+")
RULES={"550":"modified","553":"deleted","554":"added"}
def collect(paths, ids):
    if not 2<=len(ids)<=10 or len(set(ids))!=len(ids) or not all(ID.fullmatch(x) for x in ids):
        raise ValueError("Provide 2–10 distinct native Wazuh alert IDs")
    found={}
    for path in paths:
        with Path(path).open() as f:
            for line in f:
                try: e=json.loads(line)
                except ValueError: continue
                if not isinstance(e,dict) or e.get("id") not in ids: continue
                agent=e.get("agent",{}); rule=e.get("rule",{}); sc=e.get("syscheck",{})
                rid=str(rule.get("id",""))
                name=sc.get("path","")
                prefix="/var/lib/neolabs-capstone/monitored/"
                if (agent.get("name")!="neolabs-capstone-vcc" or agent.get("id")!="001"
                    or rid not in RULES or "neolabs_capstone_fixture" in rule.get("groups",[])
                    or not name.startswith(prefix) or not PROBE.fullmatch(name[len(prefix):])
                    or sc.get("event")!=RULES[rid]):
                    raise ValueError("Alert outside native rehearsal scope: "+e["id"])
                dt=datetime.fromisoformat(e["timestamp"])
                if dt.tzinfo is None: raise ValueError("Missing timezone")
                row=dict(alert_id=e["id"],agent_id="001",agent_name=agent["name"],rule_id=rid,
                         event=RULES[rid],artifact=name[len(prefix):],timestamp=dt.isoformat())
                if e["id"] in found and found[e["id"]]!=row: raise ValueError("Conflicting alert ID")
                found[e["id"]]=row
    if set(found)!=set(ids): raise ValueError("Requested alert IDs missing from selected logs")
    return {"schema":"neolabs-rehearsal-v1","alerts":[found[x] for x in ids]}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--file",action="append",help="Alert JSONL file; repeat if rotated")
    p.add_argument("--alert",action="append",required=True)
    a=p.parse_args()
    try: print(json.dumps(collect(a.file or ["/var/ossec/logs/alerts/alerts.json"],a.alert),indent=2))
    except (OSError,ValueError,KeyError,TypeError) as e: sys.exit(str(e))
if __name__=="__main__": main()
