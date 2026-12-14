#!/usr/bin/env python3
"""Mentor-only, local indexer provisioning. Never modifies existing users or roles."""
import argparse,base64,csv,getpass,json,os,re,secrets,socket,ssl,stat,subprocess,sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPSHandler,ProxyHandler,HTTPRedirectHandler
from urllib.error import HTTPError
ROLE="neolabs_capstone_soc_read"
POLICY={"cluster_permissions":["cluster_composite_ops_ro"],"index_permissions":[{"index_patterns":["wazuh-alerts-*","wazuh-monitoring-*","wazuh-statistics-*",".kibana*"],"allowed_actions":["read"]}],"tenant_permissions":[{"tenant_patterns":["global_tenant"],"allowed_actions":["kibana_all_read"]}]}
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def names(path):
    with open(path,newline="") as f:
        r=csv.DictReader(f)
        if r.fieldnames!=["username","role"]: raise ValueError("Expected username,role CSV")
        rows=list(r)
    if not 1<=len(rows)<=200: raise ValueError("Invalid roster count")
    seen=set()
    for row in rows:
        u=row["username"]
        if set(row)!={"username","role"} or not isinstance(u,str) or not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,54}",u) or row["role"] not in ("soc","red","itops","mentor") or u in seen: raise ValueError("Invalid roster")
        seen.add(u)
    return ["ss-"+r["username"] for r in rows if r["role"]=="soc"]
def credentials(path,users):
    if path.exists() or path.is_symlink():
        st=path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode & 0o077: raise ValueError("Existing file not private")
        rows=json.loads(path.read_text())
        if [x["username"] for x in rows]!=users or any(not re.fullmatch(r"[a-f0-9]{48}",x["password"]) for x in rows): raise ValueError("Credential batch differs")
        return rows
    rows=[{"username":u,"password":secrets.token_hex(24)} for u in users]
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"w") as f:
        json.dump(rows,f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
    return rows
def client(url,ca,user,password):
    p=urlsplit(url)
    if p.scheme!="https" or p.port!=9200 or p.path not in ("","/") or p.username or p.password or p.query or p.fragment: raise ValueError("Expected local https://HOST:9200")
    local={"127.0.0.1","::1"}|set(subprocess.check_output(["hostname","-I"],text=True).split())
    resolved={x[4][0] for x in socket.getaddrinfo(p.hostname,9200,type=socket.SOCK_STREAM)}
    if not resolved or not resolved<=local: raise ValueError("Indexer must resolve only to this host")
    opener=build_opener(ProxyHandler({}),HTTPSHandler(context=ssl.create_default_context(cafile=ca)),NoRedirect())
    auth="Basic "+base64.b64encode((user+":"+password).encode()).decode()
    def call(method,path,data=None,missing=False):
        req=Request(url.rstrip("/")+path,data=None if data is None else json.dumps(data).encode(),headers={"Authorization":auth,"Content-Type":"application/json"},method=method)
        try:
            with opener.open(req,timeout=15) as res: return json.load(res)
        except HTTPError as e:
            if missing and e.code==404: return None
            raise ValueError(f"{method} {path}: HTTP {e.code}") from None
    return call
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("roster");p.add_argument("--output",required=True)
    p.add_argument("--url");p.add_argument("--ca")
    p.add_argument("--apply",action="store_true")
    a=p.parse_args();users=names(a.roster)
    if not users: p.error("No SOC users")
    if not a.apply:
        print("PLAN:",len(users),"new prefixed SOC identities; no changes made.")
        print("\n".join(users));return
    if not a.url or not a.ca: p.error("--apply requires verified local --url and --ca")
    admin=client(a.url,a.ca,"admin",getpass.getpass("Existing indexer administrator password (not stored): "))
    prefix="/_plugins/_security/api/"
    rolepath=prefix+"roles/"+ROLE
    existing=admin("GET",rolepath,missing=True)
    if existing is None:
        admin("PUT",rolepath,POLICY)
    else:
        r=existing[ROLE]
        if any(r.get(k)!=v for k,v in POLICY.items()): raise ValueError("Existing role differs; no overwrite")
    rows=credentials(Path(a.output),users)
    for row in rows:
        u,pw=row["username"],row["password"]
        path=prefix+"internalusers/"+u
        old=admin("GET",path,missing=True)
        if old is None:
            admin("PUT",path,{"password":pw,"backend_roles":[],"opendistro_security_roles":[ROLE]})
        else:
            r=old[u]
            if set(r.get("opendistro_security_roles",[]))!={ROLE} or r.get("backend_roles"): raise ValueError("Existing user differs; no overwrite: "+u)
        own=client(a.url,a.ca,u,pw)("GET","/_plugins/_security/authinfo")
        if set(own.get("roles",[]))!={ROLE}: raise ValueError("Unexpected effective indexer roles: "+u)
        print("Indexer read-only identity checked:",u)
    print("INDEXER ACCOUNTS READY FOR MANAGER MAPPING; do not distribute until dashboard permission tests pass.")
    print("Private password batch:",a.output)
if __name__=="__main__":
    os.umask(0o077)
    try: main()
    except (OSError,ValueError,KeyError,TypeError) as e: sys.exit(str(e))
