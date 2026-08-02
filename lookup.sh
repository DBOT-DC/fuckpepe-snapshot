#!/bin/bash
# FUCKPEPE ($FUCKPEPE) wallet balance lookup
# Usage: ./lookup.sh <wallet_address>

WALLET=$(echo "$1" | tr '[:upper:]' '[:lower:]')
CSV="$(dirname "$0")/fuckpepe-snapshot-latest.csv"
TOTAL_SUPPLY=420690000000000

if [ -z "$WALLET" ]; then
    echo "Usage: $0 <wallet_address>"
    exit 1
fi

# Search latest snapshot (CURRENT holders)
RESULT=$(awk -F',' -v addr="$WALLET" 'NR>1 && tolower($2)==addr {print $1","$2","$3","$4","$5; exit}' "$CSV")

if [ -n "$RESULT" ]; then
    RANK=$(echo "$RESULT" | cut -d',' -f1)
    ADDRESS=$(echo "$RESULT" | cut -d',' -f2)
    BALANCE=$(echo "$RESULT" | cut -d',' -f3)
    PERCENTAGE=$(echo "$RESULT" | cut -d',' -f5)
    echo "FOUND|$RANK|$BALANCE|$PERCENTAGE"
else
    echo "NOT_FOUND"
fi
