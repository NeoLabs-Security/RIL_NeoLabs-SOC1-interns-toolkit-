#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
sudo -n true
systemctl is-active --quiet wazuh-manager
rule=/var/ossec/etc/rules/neolabs_capstone_native.xml
added=0
if sudo -n test -e "$rule"; then
  sudo -n cmp -s native-audit-rules.xml "$rule" || { echo "Existing native rules differ; mentor review required" >&2; exit 1; }
else
  if sudo -n grep -R -nE 'id="11052[0-2]"' /var/ossec/etc/rules /var/ossec/ruleset/rules; then
    echo "Native rule ID collision" >&2; exit 1
  fi
  sudo -n install -o root -g wazuh -m 0640 native-audit-rules.xml "$rule"
  added=1
fi
rollback() {
  if [ "$added" = 1 ]; then
    sudo -n rm -f "$rule"
    sudo -n systemctl restart wazuh-manager || true
  fi
}
if ! sudo -n /var/ossec/bin/wazuh-analysisd -t; then rollback; exit 1; fi
# Load rules into the running manager, not just the offline tester.
if ! sudo -n systemctl restart wazuh-manager; then rollback; exit 1; fi
if ! systemctl is-active --quiet wazuh-manager; then rollback; exit 1; fi
echo "Native audit rule config validated and manager restarted."
echo "Run verify-phase6.sh after VCC agent reconnects and mentor completes the benign probe."
