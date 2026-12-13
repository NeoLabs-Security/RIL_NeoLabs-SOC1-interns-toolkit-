#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")"
# No manager reinstall, restart, or rule replacement.
bash verify.sh
