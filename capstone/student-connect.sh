#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
[ "$#" = 2 ] || { echo "Usage: bash student-connect.sh keygen USERNAME | soc HOST | portal HOST" >&2; exit 2; }
mode=$1
value=$2
key="$HOME/.ssh/neolabs-silent-signal"
case "$mode" in
  keygen)
    [[ "$value" =~ ^[a-z0-9][a-z0-9_.-]{2,63}$ ]] || { echo "Invalid username" >&2; exit 2; }
    mkdir -p "$HOME/.ssh"; chmod 700 "$HOME/.ssh"
    if [ ! -e "$key" ] && [ ! -e "$key.pub" ]; then
      ssh-keygen -t ed25519 -f "$key" -C "$value"
    fi
    test -f "$key" && test -f "$key.pub"
    awk -v u="$value" 'NR==1 && $1=="ssh-ed25519" { print $1, $2, u }' "$key.pub"
    ;;
  soc|portal)
    [[ "$value" =~ ^[A-Za-z0-9][A-Za-z0-9.-]{0,252}$ ]] || { echo "Invalid hostname" >&2; exit 2; }
    test -f "$key"
    if [ "$mode" = soc ]; then localport=9443; target=443; else localport=8443; target=8443; fi
    echo "Keep this terminal open. Browser: https://localhost:$localport; verify application TLS."
    exec ssh -N -T -p 2222 -i "$key" -o IdentitiesOnly=yes -o ExitOnForwardFailure=yes -o StrictHostKeyChecking=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -L "127.0.0.1:$localport:127.0.0.1:$target" "neolabs-tunnel@$value"
    ;;
  *) echo "Invalid action" >&2; exit 2 ;;
esac
