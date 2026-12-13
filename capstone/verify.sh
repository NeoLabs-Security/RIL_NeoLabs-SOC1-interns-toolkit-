#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
for s in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do systemctl is-active --quiet "$s"; echo "$s active"; done
agents=$(sudo -n /var/ossec/bin/agent_control -l)
printf '%s\n' "$agents"
printf '%s\n' "$agents" | grep -Eq 'Name: neolabs-capstone-vcc,.* Active[[:space:]]*
sudo -n python3 evidence_summary.py
echo "SOC local health checked; review evidence counts separately. No synthetic fixtures counted as live evidence."
 || { echo "VCC agent not Active" >&2; exit 1; }
levels=(8 5 6 6 6 7 10 10 10 9)
n=0
while IFS= read -r line; do
  [ -n "$line" ] || continue
  if [ "$n" -ge 10 ]; then echo "Unexpected extra fixture." >&2; exit 1; fi
  expected=$((110500+n))
  level="${levels[$n]}"
  if result=$(printf '%s\n' "$line" | sudo -n /var/ossec/bin/wazuh-logtest -U "$expected:$level:json" 2>&1); then
    printf 'PASS fixture %s (level %s, decoder json)\n' "$expected" "$level"
  else
    rc=$?
    printf '%s\n' "$result" >&2
    printf 'Fixture %s failed: native logtest exit %s; expected %s:%s:json\n' "$expected" "$rc" "$expected" "$level" >&2
    exit 1
  fi
  n=$((n+1))
done < fixtures.jsonl
[ "$n" = 10 ]
sudo -n python3 evidence_summary.py
echo "SOC local health checked; review evidence counts separately. No synthetic fixtures counted as live evidence."
