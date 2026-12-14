#!/usr/bin/env python3
"""Send only local read-only health observations to the pinned private receiver."""
import json,re,ssl,subprocess,sys
from pathlib import Path
from urllib.request import Request,build_opener,HTTPSHandler,ProxyHandler,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def main():
    config=json.loads(Path("/etc/neolabs-health/reporter.json").read_text())
    if set(config)!={"role","url","token","ca"} or config["role"] not in ("vcc","soc","red","itops") or config["url"]!="https://10.20.34.210:8445" or not re.fullmatch(r"[a-f0-9]{64}",config["token"]): raise ValueError("Invalid reporter configuration")
    raw=subprocess.check_output([sys.executable,"/opt/neolabs-health/health_snapshot.py",config["role"]],timeout=45)
    if len(raw)>8192 or json.loads(raw)["role"]!=config["role"]: raise ValueError("Invalid local snapshot")
    ctx=ssl.create_default_context(cadata=config["ca"])
    op=build_opener(ProxyHandler({}),HTTPSHandler(context=ctx),NoRedirect())
    req=Request(config["url"]+"/snapshot/"+config["role"],data=raw,headers={"Authorization":"Bearer "+config["token"],"Content-Type":"application/json"},method="POST")
    with op.open(req,timeout=15) as r:
        result=json.load(r)
        if result!={"status":"accepted","role":config["role"]}: raise ValueError("Unexpected receiver response")
    print("Health snapshot accepted:",config["role"])
if __name__=="__main__":
    try: main()
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as e: sys.exit("Health reporting failed: "+str(e))
