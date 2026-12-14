#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
[ "$#" = 1 ] || { echo "Usage: bash capstone/install-student-access.sh /path/to/approved-public-keys" >&2; exit 2; }
sudo -n true
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
python3 - "$1" "$stage/keys" <<'PY'
import base64,re,struct,sys
from pathlib import Path
lines=Path(sys.argv[1]).read_text().splitlines()
if not 1<=len(lines)<=200: sys.exit("Expected 1–200 keys")
names=set(); keys=set(); out=[]
for line in lines:
    parts=line.split()
    if len(parts)!=3 or parts[0]!="ssh-ed25519" or not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,63}",parts[2]): sys.exit("Invalid key line")
    k=base64.b64decode(parts[1],validate=True)
    if len(k)!=51 or k[:15]!=struct.pack(">I",11)+b"ssh-ed25519" or k[15:19]!=struct.pack(">I",32): sys.exit("Invalid ed25519 key")
    if k in keys or parts[2] in names: sys.exit("Duplicate key or identity")
    names.add(parts[2]); keys.add(k); out.append(" ".join(parts))
Path(sys.argv[2]).write_text("\n".join(out)+"\n")
PY
test -x /usr/sbin/sshd
sudo -n test -f /etc/ssh/ssh_host_ed25519_key
if ! id neolabs-tunnel >/dev/null 2>&1; then
  sudo -n useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin neolabs-tunnel
fi
sudo -n install -d -o root -g root -m 0755 /etc/neolabs-student-ssh /run/sshd
cat > "$stage/sshd_config" <<'CONF'
Port 2222
ListenAddress 0.0.0.0
HostKey /etc/ssh/ssh_host_ed25519_key
PidFile /run/neolabs-student-sshd.pid
AuthorizedKeysFile /etc/neolabs-student-ssh/authorized_keys
AllowUsers neolabs-tunnel
AuthenticationMethods publickey
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
UsePAM yes
AllowTcpForwarding local
PermitOpen 127.0.0.1:443
AllowStreamLocalForwarding no
MaxSessions 0
PermitTTY no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
GatewayPorts no
LogLevel VERBOSE
StrictModes yes
CONF
sudo -n /usr/sbin/sshd -t -f "$stage/sshd_config"
sudo -n install -o root -g root -m 0644 "$stage/keys" /etc/neolabs-student-ssh/authorized_keys
sudo -n install -o root -g root -m 0600 "$stage/sshd_config" /etc/neolabs-student-ssh/sshd_config
sudo -n tee /etc/systemd/system/neolabs-student-ssh.service >/dev/null <<'UNIT'
[Unit]
Description=NeoLabs forwarding-only student SSH
After=network.target
[Service]
Type=simple
ExecStartPre=/usr/bin/install -d -m 0755 /run/sshd
ExecStart=/usr/sbin/sshd -D -e -f /etc/neolabs-student-ssh/sshd_config
Restart=on-failure
[Install]
WantedBy=multi-user.target
UNIT
sudo -n systemctl daemon-reload
sudo -n systemctl enable --now neolabs-student-ssh
sudo -n systemctl is-active --quiet neolabs-student-ssh
sudo -n /usr/sbin/sshd -T -f /etc/neolabs-student-ssh/sshd_config | grep -E '^(port|permitopen|maxsessions|allowtcpforwarding|passwordauthentication) '
echo "Forwarding-only listener configured. No AWS rules changed; verify permitted and denied forwarding before release."
