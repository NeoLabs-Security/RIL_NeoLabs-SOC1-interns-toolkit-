#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
trap 'echo "FAILED at line $LINENO; inspect the preceding error before retrying." >&2' ERR
cd "$(dirname "$0")"
if [ "$(id -u)" = 0 ]; then echo "Run as the mentor SSH user, not root." >&2; exit 1; fi
. /etc/os-release
if [ "$ID" != ubuntu ] || [ "$(uname -m)" != x86_64 ]; then echo "Expected Ubuntu x86_64." >&2; exit 1; fi

if ! sudo -n true 2>/dev/null; then
  echo "Deployment requires existing passwordless sudo for the mentor SSH user; no password will be requested." >&2
  exit 1
fi
sudo -n apt-get update
sudo -n apt-get install -y ca-certificates curl python3
if ! systemctl is-active --quiet wazuh-manager || ! systemctl is-active --quiet wazuh-indexer || ! systemctl is-active --quiet wazuh-dashboard || ! systemctl is-active --quiet filebeat; then
  for pkg in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do
    if dpkg -s "$pkg" 2>/dev/null | grep -q 'Status: install ok installed'; then
      echo "Existing/partial Wazuh installation detected; repair manually before retrying." >&2; exit 1
    fi
  done
  cpu=$(nproc)
  mem_kib=$(awk '/MemTotal/{print $2}' /proc/meminfo)
  disk_kib=$(df -Pk / | awk 'END{print $4}')
  printf 'SOC resources: %s vCPU, %s MiB usable RAM, %s GiB free root disk\n' "$cpu" "$((mem_kib / 1024))" "$((disk_kib / 1048576))"
  # Accept the mentor-approved 2 vCPU / 8 GiB EC2 lab profile.
  # Usable guest RAM is slightly smaller than the nominal instance allocation.
  if [ "$cpu" -lt 2 ] || [ "$mem_kib" -lt 7500000 ] || [ "$disk_kib" -lt 52428800 ]; then
    echo "Need at least 2 vCPUs, approximately 8 GiB RAM and 50 GiB free disk." >&2; exit 1
  fi
  if [ "$cpu" -lt 4 ]; then
    echo "WARNING: 2-vCPU training profile is below Wazuh's recommended all-in-one CPU sizing; monitor load and indexing latency."
    install_mode=compact
  else
    install_mode=standard
  fi
  sudo -n install -d -m 0700 /var/lib/neolabs-wazuh-install
  sudo -n curl -fsSL --proto '=https' https://packages.wazuh.com/4.14/wazuh-install.sh -o /var/lib/neolabs-wazuh-install/wazuh-install.sh
  echo "Installer credentials will appear on the terminal; keep them private."
  if [ "$install_mode" = compact ]; then
    # Only relax the upstream hardware check after our own CPU/RAM/disk checks.
    # Do not bypass package signatures, service checks or fixture tests.
    sudo -n bash -c 'cd /var/lib/neolabs-wazuh-install && bash ./wazuh-install.sh -a --ignore-check'
  else
    sudo -n bash -c 'cd /var/lib/neolabs-wazuh-install && bash ./wazuh-install.sh -a'
  fi
fi
for unit in wazuh-manager wazuh-indexer wazuh-dashboard filebeat; do
  sudo -n systemctl is-active --quiet "$unit" || { echo "$unit not active" >&2; exit 1; }
done
version=$(dpkg -s wazuh-manager | awk '/^Version:/{print $2}')
case "$version" in 4.14.*) ;; *) echo "Unexpected manager version $version" >&2; exit 1;; esac
rule=/var/ossec/etc/rules/neolabs_capstone_fixture.xml
if sudo -n test -f "$rule"; then
  sudo -n cmp -s fixture-rules.xml "$rule" || { echo "Existing fixture rules differ; review manually." >&2; exit 1; }
else
  if sudo -n grep -R -nE 'id="11050[0-9]"' /var/ossec/etc/rules /var/ossec/ruleset/rules; then
    echo "Fixture rule ID collision; stop." >&2; exit 1
  fi
  sudo -n install -o root -g wazuh -m 0640 fixture-rules.xml "$rule"
  if ! sudo -n /var/ossec/bin/wazuh-analysisd -t; then sudo -n rm -f "$rule"; exit 1; fi
fi
sudo -n /var/ossec/bin/wazuh-analysisd -t
# Use Wazuh's documented native unit-test exit status, not terminal output parsing.
# Assert the rule ID, severity and JSON decoder for each single-line fixture.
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
echo "SOC STAGING PASS: 10/10 offline fixtures; no live C2 detection validated."
echo "Manager package version: $version (use this exact version for the VCC agent)"
echo "Use restricted HTTPS/SSH tunnel; native SOC accounts still require provisioning."
