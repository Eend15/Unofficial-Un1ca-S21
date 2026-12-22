#!/usr/bin/env bash
# Decode the health service's own policy files. The app's key is the SHA-256 of the policy name.
# usage: read_sdhms_policy.sh APK POLICY_NAME OUTDIR
set -euo pipefail
K=$(printf %s "$2" | sha256sum | cut -d' ' -f1); mkdir -p "$3"
for a in siop_default siop_model ssrm_default; do
    unzip -p "$1" "assets/$a" > "$3/$a.enc"; iv=$(head -c 16 "$3/$a.enc" | od -An -tx1 | tr -d ' \n')
    tail -c +17 "$3/$a.enc" | openssl enc -d -aes-256-cbc -K "$K" -iv "$iv" > "$3/$a.xml"; rm "$3/$a.enc"
    head -c 5 "$3/$a.xml" | grep -q '<?xml' || { echo "$a did not decode"; exit 1; }
done
