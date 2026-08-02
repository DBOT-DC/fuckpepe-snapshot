# 🐸 $FUCKPEPE Token Snapshot — Dogechain

> **420.69T supply · 4,897 holders · 99.92% coverage**
> Snapshot taken August 2, 2026 — 5 days before Dogechain shutdown

## What This Is

Complete holder snapshot of **$FUCKPEPE** token on Dogechain Network, captured before the chain shutdown (~Aug 7, 2026). Includes all current holders with balances, ranked by holdings.

## Token Info

| Field | Value |
|-------|-------|
| **Name** | FUCK PEPE |
| **Symbol** | FUCKPEPE |
| **Contract** | `0xA6D7137aF64280e3eb8715aB6766740984Dd35E7` |
| **Chain** | Dogechain |
| **Decimals** | 9 |
| **Total Supply** | 420,690,000,000,000 (420.69T) |

## Snapshot Details

| Field | Value |
|-------|-------|
| **Date** | 2026-08-02 |
| **Block** | 62,332,289 |
| **Holders** | 4,897 |
| **Supply Coverage** | 99.92% |
| **Method** | Blockscout API (`getTokenHolders`) |
| **SHA-256** | `f73c943bdddbf40b4f505a14b945fab5c274aeefb957e168cd8ab354e25085aa` |

## Files

| File | Description |
|------|-------------|
| [`fuckpepe-snapshot-latest.csv`](fuckpepe-snapshot-latest.csv) | **Current holders** — all 4,897 addresses, ranked by balance |
| [`fuckpepe-snapshot-ever-held.csv`](fuckpepe-snapshot-ever-held.csv) | **Ever-held master list** — all addresses that have ever held $FUCKPEPE |
| [`snapshot-latest.json`](snapshot-latest.json) | Machine-readable snapshot metadata |
| [`weekly/`](weekly/) | Weekly snapshot history |

## CSV Format

```csv
rank,address,balance_raw,balance_formatted,percentage_of_supply
1,0x73b56aa56b35a9...,122454486376334769745277,122454486376334.777000000,29.108010
```

| Column | Description |
|--------|-------------|
| `rank` | Holder rank (1 = largest holder) |
| `address` | Wallet address (checksummed) |
| `balance_raw` | Raw token balance (before decimals) |
| `balance_formatted` | Human-readable balance (9 decimals) |
| `percentage_of_supply` | Percentage of total supply |

## Distribution

| Tier | Holdings | % of Supply |
|------|----------|-------------|
| Top 10 | 394.26T | 93.72% |
| Top 100 | 420.35T | 99.92% |
| Burn address | 80.21T | 19.07% |

## Usage

### Looking up a wallet

```bash
./lookup.sh 0xYourWalletAddress
# Output: FOUND|rank|balance_raw|percentage
# Or: NOT_FOUND
```

### Python

```python
import csv

with open("fuckpepe-snapshot-latest.csv") as f:
    for row in csv.DictReader(f):
        if row["address"].lower() == "0xyouraddress":
            print(f"Rank #{row['rank']}: {float(row['balance_formatted']):,.2f} FUCKPEPE ({row['percentage_of_supply']}%)")
            break
```

## Related

- [$OMNOM Snapshot](https://github.com/DBOT-DC/omnom-snapshot) — Same format for $OMNOM token
- [Dogechain Exporter](https://github.com/DBOT-DC/dogechain-exporter) — Export wallet transactions before shutdown

## License

MIT — This is public on-chain data. Use freely.
