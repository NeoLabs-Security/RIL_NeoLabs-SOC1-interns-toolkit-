#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
for s in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do systemctl is-active --quiet "$s"; echo "$s active"; done
sudo -n /var/ossec/bin/agent_control -l
sudo -n python3 evidence_summary.py
echo "SOC local health checked; review evidence counts separately. No synthetic fixtures counted as live evidence."
