#!/usr/bin/env python3
"""Export selected actual endpoint alert records, not raw logs."""
import argparse,json,re,sys,uuid
from pathlib import Path
from datetime import datetime
RULES={"110600":"known_executable_running","110601":"known_file_present","110602":"process_exit_confirmed","110603":"file_quarantined","110604":"containment_pending"}
def stamp(v):
    t=datetime.fromisoformat(v)
    if t.tzinfo is None: raise ValueError("Timezone required")
    return v
def select_event(e):
    rid=str(e["rule"]["id"]);d=e["data"]
    if e["agent"]["id"]!="001" or e["agent"]["name"]!="neolabs-capstone-vcc" or RULES.get(rid)!=d["event"] or d["source"]!="neolabs_endpoint" or d["mode"]!="native_observation" or not re.fullmatch(r"[a-f0-9]{64}",d["sha256"]): raise ValueError("Not an actual selected endpoint observation")
    event={"alert_id":e["id"],"agent_id":"001","rule_id":rid,"event":d["event"],"sha256":d["sha256"],"event_id":str(uuid.UUID(d["event_id"])),"observed_at":stamp(d["observed_at"]),"alert_at":stamp(e["timestamp"])}
    for k in ("pid","start_ticks","executable","case_id","artifact","quarantine_path"):
        if k in d: event[k]=str(d[k])
    return event
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--alert",action="append",required=True)
    p.add_argument("--file",action="append")
    a=p.parse_args()
    if not 1<=len(a.alert)<=10 or len(set(a.alert))!=len(a.alert) or any(not re.fullmatch(r"[0-9]+\.[0-9]+",x) for x in a.alert): p.error("Use 1–10 unique native alert IDs")
    selected={}
    for path in a.file or ["/var/ossec/logs/alerts/alerts.json"]:
        with Path(path).open() as f:
            for line in f:
                try: e=json.loads(line)
                except ValueError: continue
                if isinstance(e,dict) and e.get("id") in a.alert: selected[e["id"]]=select_event(e)
    if set(selected)!=set(a.alert): sys.exit("Missing requested native alert IDs")
    print(json.dumps({"schema":"neolabs-endpoint-v1","alerts":[selected[x] for x in a.alert]},indent=2))
if __name__=="__main__":
    try: main()
    except (OSError,ValueError,TypeError,KeyError) as e: sys.exit("Export refused: "+str(e))
