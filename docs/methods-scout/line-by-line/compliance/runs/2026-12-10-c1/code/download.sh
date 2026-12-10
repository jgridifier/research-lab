#!/usr/bin/env bash
# Fetch the public inputs for C1 (not committed). Apache-2.0 (CTID), ATT&CK terms of use, NIST public.
set -euo pipefail; D=${1:-./data}; mkdir -p "$D"
R=https://raw.githubusercontent.com/center-for-threat-informed-defense/mappings-explorer/main
curl -sf -o "$D/map_16_1.json" $R/mappings/nist_800_53/attack-16.1/nist_800_53-rev5/enterprise/nist_800_53-rev5_attack-16.1-enterprise.json
curl -sf -o "$D/ent16.json" https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack-16.1.json
curl -sf -o "$D/oscal_53r5.json" https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json
echo "now: python c1.py $D ./outputs"
