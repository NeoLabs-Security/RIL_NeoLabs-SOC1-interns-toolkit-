#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
sudo -n true
systemctl is-active --quiet wazuh-manager
rule=/var/ossec/etc/rules/neolabs_endpoint.xml
added=0
if sudo -n test -e "$rule"; then
 sudo -n cmp -s endpoint-rules.xml "$rule" || { echo "Existing endpoint rules differ; review manually"; exit 1; }
else
 if sudo -n grep -R -nE "id=['\"]11060[0-5]['\"]" /var/ossec/etc/rules /var/ossec/ruleset/rules; then echo "Rule ID collision"; exit 1; fi
 sudo -n install -o root -g wazuh -m 0640 endpoint-rules.xml "$rule"
 added=1
fi
rollback() {
 if [ "$added" = 1 ]; then sudo -n rm -f "$rule"; sudo -n systemctl restart wazuh-manager || true; fi
}
if ! sudo -n /var/ossec/bin/wazuh-analysisd -t || ! bash verify-endpoint-rules.sh; then rollback; exit 1; fi
if ! sudo -n systemctl restart wazuh-manager || ! systemctl is-active --quiet wazuh-manager; then rollback; exit 1; fi
echo "Native endpoint rules installed. Offline logtest does not prove live telemetry."
