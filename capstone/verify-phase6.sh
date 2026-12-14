#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
bash verify.sh
sudo -n /var/ossec/bin/wazuh-analysisd -t
sudo -n cmp -s native-audit-rules.xml /var/ossec/etc/rules/neolabs_capstone_native.xml
sudo -n python3 phase6_evidence.py "$@"
echo "SOC PHASE 6 CONFIG PASS. Review observed categories and probe results separately."
