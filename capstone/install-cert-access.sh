#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
[ "$#" = 1 ] || { echo "Usage: bash capstone/install-cert-access.sh VERIFIED_SOC_CA.pub" >&2; exit 2; }
sudo -n true
ca=$(realpath -- "$1")
python3 - "$ca" <<'PY'
import base64,struct,sys
from pathlib import Path
v=Path(sys.argv[1]).read_text().split()
if len(v)<2 or v[0]!="ssh-ed25519": raise SystemExit("Expected public Ed25519 CA")
k=base64.b64decode(v[1],validate=True)
if len(k)!=51 or k[:15]!=struct.pack(">I",11)+b"ssh-ed25519" or k[15:19]!=struct.pack(">I",32): raise SystemExit("Invalid CA")
PY
if sudo -n test -f /etc/neolabs-student-ssh/sshd_config; then echo "Manual student listener exists; mentor must review migration before continuing." >&2; exit 1; fi
if ! id neolabs-tunnel >/dev/null 2>&1; then
  sudo -n useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin neolabs-tunnel
fi
dir=/etc/neolabs-cert-ssh
sudo -n install -d -o root -g root -m 0755 "$dir" /run/sshd
if sudo -n test -f "$dir/ca.pub"; then
  sudo -n cmp -s "$ca" "$dir/ca.pub" || { echo "Existing CA differs; review before rotating" >&2; exit 1; }
else
  sudo -n install -o root -g root -m 0644 "$ca" "$dir/ca.pub"
fi
printf 'neolabs-soc\n' | sudo -n tee "$dir/principals" >/dev/null
sudo -n chmod 644 "$dir/principals"
stage=$(mktemp -d); trap 'rm -rf "$stage"' EXIT
cat > "$stage/config" <<'CONF'
Port 2222
ListenAddress 0.0.0.0
HostKey /etc/ssh/ssh_host_ed25519_key
PidFile /run/neolabs-cert-sshd.pid
AllowUsers neolabs-tunnel
AuthenticationMethods publickey
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
UsePAM yes
AuthorizedKeysFile none
TrustedUserCAKeys /etc/neolabs-cert-ssh/ca.pub
AuthorizedPrincipalsFile /etc/neolabs-cert-ssh/principals
PubkeyAcceptedAlgorithms ssh-ed25519-cert-v01@openssh.com
CASignatureAlgorithms ssh-ed25519
AllowTcpForwarding local
PermitOpen 127.0.0.1:443
AllowStreamLocalForwarding no
PermitListen none
MaxSessions 0
PermitTTY no
PermitUserRC no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
GatewayPorts no
LogLevel VERBOSE
StrictModes yes
CONF
sudo -n /usr/sbin/sshd -t -f "$stage/config"
sudo -n install -o root -g root -m 0600 "$stage/config" "$dir/sshd_config"
sudo -n tee /etc/systemd/system/neolabs-cert-ssh.service >/dev/null <<'UNIT'
[Unit]
Description=NeoLabs certificate-only forwarding service
After=network.target
[Service]
Type=simple
ExecStartPre=/usr/bin/install -d -m 0755 /run/sshd
ExecStart=/usr/sbin/sshd -D -e -f /etc/neolabs-cert-ssh/sshd_config
Restart=on-failure
[Install]
WantedBy=multi-user.target
UNIT
sudo -n systemctl daemon-reload
sudo -n systemctl enable neolabs-cert-ssh
sudo -n systemctl restart neolabs-cert-ssh
sudo -n systemctl is-active --quiet neolabs-cert-ssh
sudo -n /usr/sbin/sshd -T -f "$dir/sshd_config" | grep -E '^(port|permitopen|maxsessions|allowtcpforwarding|passwordauthentication|trustedusercakeys) '
echo "Certificate-only listener installed. Test authentication and negative forwarding cases before student release."
