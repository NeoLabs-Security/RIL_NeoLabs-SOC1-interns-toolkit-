#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
[ "$#" = 1 ] || { echo "Usage: bash capstone/install-health-reporter.sh /path/to/soc.json" >&2; exit 2; }
sudo -n true
config=$(realpath -- "$1")
python3 - "$config" <<'PY'
import json,re,ssl,sys
from pathlib import Path
p=Path(sys.argv[1]); c=json.loads(p.read_text())
if p.stat().st_mode&0o077 or set(c)!={"role","url","token","ca"} or c["role"]!="soc" or c["url"]!="https://10.20.34.210:8445" or not re.fullmatch(r"[a-f0-9]{64}",c["token"]): raise SystemExit("Invalid or non-private role bundle")
ssl.create_default_context(cadata=c["ca"])
PY
if ! id neolabs-health >/dev/null 2>&1; then
 sudo -n useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin neolabs-health
fi
sudo -n install -d -o root -g neolabs-health -m 0750 /etc/neolabs-health
sudo -n install -d -o root -g root -m 0755 /opt/neolabs-health
sudo -n install -o root -g neolabs-health -m 0640 "$config" /etc/neolabs-health/reporter.json
sudo -n install -o root -g root -m 0644 health_reporter.py health_snapshot.py /opt/neolabs-health/
sudo -n tee /etc/systemd/system/neolabs-health-report.service >/dev/null <<'UNIT'
[Unit]
Description=NeoLabs periodic local health observation
After=network-online.target
[Service]
Type=oneshot
User=neolabs-health
Group=neolabs-health
ExecStart=/usr/bin/python3 /opt/neolabs-health/health_reporter.py
TimeoutStartSec=75
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
UMask=0077
UNIT
sudo -n tee /etc/systemd/system/neolabs-health-report.timer >/dev/null <<'UNIT'
[Unit]
Description=NeoLabs health report every five minutes
[Timer]
OnBootSec=30s
OnUnitActiveSec=5min
AccuracySec=15s
[Install]
WantedBy=timers.target
UNIT
sudo -n systemctl daemon-reload
sudo -n systemctl start neolabs-health-report.service
sudo -n systemctl enable --now neolabs-health-report.timer
sudo -n systemctl is-active --quiet neolabs-health-report.timer
echo "soc health reporter: first observation accepted, timer active."
