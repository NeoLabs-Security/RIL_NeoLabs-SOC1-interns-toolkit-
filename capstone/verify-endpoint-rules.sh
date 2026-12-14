#!/usr/bin/env bash
set -Eeuo pipefail
# Samples are only sent to wazuh-logtest, never to the live alert stream.
while read -r id level event; do
 sample=$(python3 -c 'import json,sys; print(json.dumps({"source":"neolabs_endpoint","mode":"native_observation","event":sys.argv[1],"sha256":"a"*64}))' "$event")
 if ! printf '%s\n' "$sample" | sudo -n /var/ossec/bin/wazuh-logtest -U "$id:$level:json"; then echo "Offline rule test failed: $event"; exit 1; fi
done <<'EOF'
110600 12 known_executable_running
110601 10 known_file_present
110602 5 process_exit_confirmed
110603 5 file_quarantined
110604 10 containment_pending
EOF
echo "Five JSON rule samples passed. Scoped audit rule 110605 requires actual native audit evidence."
