#!/usr/bin/env python3
"""Local read-only health snapshot; no remote connections or credentials."""
import json, shutil, subprocess, sys
from datetime import datetime, timezone
ROLE=sys.argv[1] if len(sys.argv)==2 else ""
SERVICES={"vcc":["auditd","wazuh-agent","docker"],"soc":["wazuh-manager","wazuh-indexer","wazuh-dashboard","filebeat"],"itops":["neolabs-portal"],"red":[]}
if ROLE not in SERVICES: sys.exit("Usage: health_snapshot.py vcc|soc|itops|red")
def active(unit):
    try: return subprocess.run(["systemctl","is-active","--quiet",unit],timeout=5).returncode==0
    except (OSError,subprocess.TimeoutExpired): return False
d=shutil.disk_usage("/")
mem={}
with open("/proc/meminfo") as f:
    for line in f:
        k,v=line.split(":",1)
        if k in ("MemTotal","MemAvailable"): mem[k]=int(v.split()[0])
print(json.dumps({"role":ROLE,"observed_at":datetime.now(timezone.utc).isoformat(),"disk_free_gib":round(d.free/2**30,2),"memory_available_mib":round(mem["MemAvailable"]/1024),"memory_total_mib":round(mem["MemTotal"]/1024),"services":{s:active(s) for s in SERVICES[ROLE]}}))
