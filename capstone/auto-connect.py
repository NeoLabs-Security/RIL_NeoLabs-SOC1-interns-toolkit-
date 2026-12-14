#!/usr/bin/env python3
"""Automatic capstone enrollment and forwarding-only student connection."""
import getpass,json,os,re,ssl,subprocess,sys,tempfile,time
from pathlib import Path
from urllib.request import Request,build_opener,HTTPSHandler,ProxyHandler,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def main():
    ca=Path(__file__).with_name("enrollment-ca.pem")
    if not ca.is_file(): raise SystemExit("Mentor release certificate missing: obtain verified enrollment-ca.pem before connecting.")
    host="51.20.75.89"
    url="https://"+host+":8444/enroll"
    ctx=ssl.create_default_context(cafile=str(ca))
    opener=build_opener(ProxyHandler({}),HTTPSHandler(context=ctx),NoRedirect())
    name=input("Assigned portal username: ").strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,63}",name): raise SystemExit("Invalid username")
    pw=getpass.getpass("Individual portal password: ")
    processes=[]
    with tempfile.TemporaryDirectory(prefix="neolabs-") as d:
        p=Path(d); key=p/"identity"; known=p/"known_hosts"
        subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",str(key)],check=True)
        pub=" ".join(key.with_suffix(".pub").read_text().split()[:2])
        req=Request(url,data=json.dumps({"username":name,"password":pw,"public_key":pub}).encode(),headers={"Content-Type":"application/json"},method="POST")
        del pw
        try:
            with opener.open(req,timeout=30) as res: data=json.load(res)
        except Exception as exc: raise SystemExit("Enrollment failed: "+str(exc))
        eps=data["endpoints"]; seen=set()
        if not isinstance(eps,list) or not 1<=len(eps)<=2: raise SystemExit("Invalid endpoint response")
        lines=[]
        for e in eps:
            role=e["service"]; h=e["host"]; hk=e["host_key"]; cert=e["certificate"]
            if role not in ("soc","portal") or role in seen or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}",h) or not re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/=]+",hk) or not re.fullmatch(r"ssh-ed25519-cert-v01@openssh.com [A-Za-z0-9+/=]+(?: [^\r\n]*)?",cert): raise SystemExit("Invalid endpoint")
            seen.add(role); lines.append("["+h+"]:2222 "+hk)
            (p/(role+"-cert.pub")).write_text(cert+"\n")
        if "portal" not in seen: raise SystemExit("Portal resource absent")
        known.write_text("\n".join(lines)+"\n")
        try:
            for e in eps:
                role=e["service"]; local,target=(9443,443) if role=="soc" else (8443,8443)
                cmd=["ssh","-N","-T","-p","2222","-i",str(key),"-o","CertificateFile="+str(p/(role+"-cert.pub")),"-o","IdentitiesOnly=yes","-o","BatchMode=yes","-o","ExitOnForwardFailure=yes","-o","StrictHostKeyChecking=yes","-o","UserKnownHostsFile="+str(known),"-o","GlobalKnownHostsFile=/dev/null","-o","HostKeyAlgorithms=ssh-ed25519","-o","ServerAliveInterval=30","-o","ServerAliveCountMax=3","-L",f"127.0.0.1:{local}:127.0.0.1:{target}","neolabs-tunnel@"+e["host"]]
                processes.append(subprocess.Popen(cmd))
            time.sleep(3)
            if any(p.poll() is not None for p in processes): raise SystemExit("Tunnel startup failed; contact mentor.")
            for role in sorted(seen): print(("SOC: https://localhost:9443" if role=="soc" else "Portal: https://localhost:8443"),flush=True)
            print("Verify application TLS and sign in with individual application credentials. Keep this terminal open.",flush=True)
            while all(p.poll() is None for p in processes): time.sleep(1)
            raise SystemExit("Connection ended; reconnect to obtain new certificates.")
        except KeyboardInterrupt: pass
        finally:
            for proc in processes:
                if proc.poll() is None: proc.terminate()
            for proc in processes:
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: proc.kill();proc.wait()
if __name__=="__main__":
    os.umask(0o077)
    main()
