#!/usr/bin/env python3
"""
FUCKPEPE holder snapshot — final pre-shutdown capture.
Dogechain shuts down Aug 8, 2026 12:00 UTC. This script captures the final state.

Contract: 0xA6D7137aF64280e3eb8715aB6766740984Dd35E7
Decimals: 9
Supply: 420,690,000,000,000
"""
import json, time, os, hashlib, requests, csv, subprocess
from datetime import datetime, timezone

RPCS = ["https://dogechain.rpc.thirdweb.com", "https://rpc01-sg.dogechain.dog", "https://rpc.dogechain.dog"]
TOKEN = "0xA6D7137aF64280e3eb8715aB6766740984Dd35E7"
TOKEN_NAME = "FUCKPEPE"
DECIMALS = 9
EXPECTED_SUPPLY = 420690000000000000000000  # 420.69T

DOGCHAIN_SHUTDOWN = datetime(2026, 8, 8, 12, 0, 0, tzinfo=timezone.utc)
SNAPSHOT_DIR = os.path.join(os.path.dirname(__file__), "weekly")
os.makedirs(SNAPSHOT_DIR, exist_ok=True)

BASELINE_HOLDERS = 4919  # pre-announcement snapshot (Jun 7)
BASELINE_DATE = "2026-06-07T23:59:58Z"


def get_latest_block():
    for rpc in RPCS:
        try:
            r = requests.post(rpc, json={"jsonrpc": "2.0", "method": "eth_blockNumber", "params": [], "id": 1}, timeout=10)
            return int(r.json()["result"], 16)
        except:
            continue
    return None


def get_total_supply(block):
    data = "0x18160ddd"
    for rpc in RPCS:
        try:
            r = requests.post(rpc, json={"jsonrpc": "2.0", "method": "eth_call", "params": [{"to": TOKEN, "data": data}, hex(block)], "id": 1}, timeout=10)
            return int(r.json()["result"], 16)
        except:
            continue
    return None


def get_holders_from_blockscout():
    BASE = "https://explorer.dogechain.dog"
    all_holders = []
    page = 1
    offset = 10000
    while True:
        url = f"{BASE}/api?module=token&action=getTokenHolders&contractaddress={TOKEN}&page={page}&offset={offset}"
        try:
            resp = requests.get(url, timeout=30)
            data = resp.json()
            if data.get("status") == "1" and data.get("result"):
                result = data["result"]
                if not result:
                    break
                all_holders.extend(result)
                page += 1
            else:
                break
        except:
            break
    return all_holders


def main():
    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    if now > DOGCHAIN_SHUTDOWN:
        print(f"⛔ DOGECHAIN SHUTDOWN PASSED: {DOGCHAIN_SHUTDOWN.isoformat()}")
        return

    hours_remaining = (DOGCHAIN_SHUTDOWN - now).total_seconds() / 3600

    latest_block = get_latest_block()
    if not latest_block:
        print("ERROR: Could not connect to any RPC")
        return

    print(f"Snapshot: {timestamp}")
    print(f"Latest block: {latest_block}")

    total_supply = get_total_supply(latest_block)
    print(f"Total supply: {total_supply / 10**DECIMALS:,.0f} {TOKEN_NAME}" if total_supply else "Supply: unknown")

    holders = get_holders_from_blockscout()
    print(f"Holders from BlockScout: {len(holders)}")

    total_bal = sum(int(h['value']) for h in holders)
    sorted_holders = sorted(holders, key=lambda x: int(x['value']), reverse=True)

    top10 = sum(int(h['value']) for h in sorted_holders[:10])
    top100 = sum(int(h['value']) for h in sorted_holders[:100])

    snapshot = {
        "snapshot_method": "BlockScout API current holders (real-time snapshot)",
        "snapshot_date": timestamp,
        "block_number": latest_block,
        "token": TOKEN_NAME,
        "token_name": "FUCK PEPE",
        "contract": TOKEN,
        "chain": "dogechain",
        "decimals": DECIMALS,
        "total_supply": str(total_supply) if total_supply else "unknown",
        "total_supply_formatted": f"{total_supply / 10**DECIMALS:,.0f}" if total_supply else "unknown",
        "holders_count": len(sorted_holders),
        "total_balance_raw": str(total_bal),
        "total_balance_formatted": f"{total_bal / 10**DECIMALS:,.2f}",
        "supply_coverage_pct": f"{total_bal / EXPECTED_SUPPLY * 100:.2f}%",
        "top10_pct": f"{top10 / EXPECTED_SUPPLY * 100:.2f}%",
        "top100_pct": f"{top100 / EXPECTED_SUPPLY * 100:.2f}%",
        "holders_top100": sorted_holders[:100],
        "distribution": {
            "top10_addresses": [h.get("address") or h.get("holderAddress", "") for h in sorted_holders[:10]],
            "top10_pct": f"{top10 / EXPECTED_SUPPLY * 100:.2f}%",
            "top100_pct": f"{top100 / EXPECTED_SUPPLY * 100:.2f}%",
        },
        "baseline_ref": {
            "date": BASELINE_DATE,
            "holders": BASELINE_HOLDERS,
        },
        "reconciliation": {
            "baseline_holders": BASELINE_HOLDERS,
            "current_holders": len(sorted_holders),
            "holder_change": len(sorted_holders) - BASELINE_HOLDERS,
        },
    }

    date_str = now.strftime("%Y-%m-%d")

    # Save JSON
    json_path = os.path.join(SNAPSHOT_DIR, f"weekly-{date_str}.json")
    with open(json_path, "w") as f:
        json.dump(snapshot, f, indent=2)
    print(f"Saved: {json_path}")

    # Save CSV
    csv_path = os.path.join(SNAPSHOT_DIR, f"weekly-{date_str}.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["rank", "address", "balance_raw", "balance_formatted", "percentage_of_supply"])
        writer.writeheader()
        for i, h in enumerate(sorted_holders):
            addr = h.get("address") or h.get("holderAddress", "")
            writer.writerow({
                "rank": i + 1,
                "address": addr,
                "balance_raw": h["value"],
                "balance_formatted": f"{int(h['value']) / 10**DECIMALS:.9f}",
                "percentage_of_supply": f"{int(h['value']) / EXPECTED_SUPPLY * 100:.6f}",
            })
    print(f"CSV: {csv_path}")

    # Copy to lookup path
    import shutil
    LOOKUP_PATH = os.path.join(os.path.dirname(__file__), "fuckpepe-snapshot-latest.csv")
    shutil.copy2(csv_path, LOOKUP_PATH)
    print(f"Lookup updated: {LOOKUP_PATH}")

    # Update ever-held master list
    EVER_HELD_PATH = os.path.join(os.path.dirname(__file__), "fuckpepe-snapshot-ever-held.csv")
    PRE_PATH = os.path.join(os.path.dirname(__file__), "fuckpepe-snapshot-pre-announcement.csv")

    all_sources = [PRE_PATH]
    for f in sorted(os.listdir(SNAPSHOT_DIR)):
        if f.endswith(".csv"):
            all_sources.append(os.path.join(SNAPSHOT_DIR, f))

    ever_holders = {}
    for src in sorted(all_sources):
        src_label = os.path.basename(src).replace(".csv", "").replace("fuckpepe-snapshot-", "").replace("weekly-", "wk-")
        try:
            with open(src, newline="") as sf:
                for row in csv.DictReader(sf):
                    addr = row["address"].lower()
                    bal_raw = int(row["balance_raw"])
                    if addr not in ever_holders:
                        ever_holders[addr] = {
                            "max_balance_raw": bal_raw,
                            "max_balance_formatted": row["balance_formatted"],
                            "max_pct": float(row["percentage_of_supply"]),
                            "best_rank": int(row["rank"]),
                            "snapshots": [src_label],
                            "first_seen": src_label,
                        }
                    else:
                        if bal_raw > ever_holders[addr]["max_balance_raw"]:
                            ever_holders[addr]["max_balance_raw"] = bal_raw
                            ever_holders[addr]["max_balance_formatted"] = row["balance_formatted"]
                            ever_holders[addr]["max_pct"] = float(row["percentage_of_supply"])
                        if int(row["rank"]) < ever_holders[addr]["best_rank"]:
                            ever_holders[addr]["best_rank"] = int(row["rank"])
                        if src_label not in ever_holders[addr]["snapshots"]:
                            ever_holders[addr]["snapshots"].append(src_label)
        except Exception as e:
            print(f"  Warning: could not read {src}: {e}")

    sorted_ever = sorted(ever_holders.items(), key=lambda x: x[1]["max_balance_raw"], reverse=True)
    with open(EVER_HELD_PATH, "w", newline="") as ef:
        writer = csv.writer(ef)
        writer.writerow(["rank", "address", "max_balance_raw", "max_balance_formatted",
                         "max_percentage", "best_rank", "snapshot_count", "snapshots", "first_seen"])
        for i, (addr, d) in enumerate(sorted_ever):
            writer.writerow([i + 1, addr, d["max_balance_raw"], d["max_balance_formatted"],
                             f"{d['max_pct']:.6f}", d["best_rank"], len(d["snapshots"]),
                             ",".join(d["snapshots"]), d["first_seen"]])
    print(f"Ever-held updated: {EVER_HELD_PATH} ({len(sorted_ever):,} total unique holders)")

    # Telegram-formatted report
    fmt_bal = lambda raw: f"{raw / 10**DECIMALS / 10**12:,.1f}T" if raw >= 10**DECIMALS * 10**12 else f"{raw / 10**DECIMALS / 10**9:,.1f}B" if raw >= 10**DECIMALS * 10**9 else f"{raw / 10**DECIMALS / 10**6:,.1f}M" if raw >= 10**DECIMALS * 10**6 else f"{raw / 10**DECIMALS:,.0f}"
    diff = len(sorted_holders) - BASELINE_HOLDERS
    diff_str = f"+{diff}" if diff >= 0 else str(diff)

    lines = [
        f"📊 **FUCKPEPE Snapshot** — {now.strftime('%B %d, %Y')}",
        f"",
        f"👤 Holders: {len(sorted_holders):,} (baseline {diff_str})",
        f"📦 Supply: {total_supply / 10**DECIMALS:,.0f}" if total_supply else "📦 Supply: unknown",
        f"🔗 Block: {latest_block:,}",
        f"",
        f"**Top 10 Holders** ({top10 / EXPECTED_SUPPLY * 100:.1f}% of supply):",
    ]
    for i, h in enumerate(sorted_holders[:10]):
        addr = h.get("address") or h.get("holderAddress", "")
        short = addr[:6] + "..." + addr[-4:]
        bal = int(h["value"])
        pct = bal / EXPECTED_SUPPLY * 100
        lines.append(f"{i+1}. `{short}` — {fmt_bal(bal)} ({pct:.2f}%)")

    lines.append("")
    lines.append(f"📊 Top 10: {top10 / EXPECTED_SUPPLY * 100:.1f}% | Top 100: {top100 / EXPECTED_SUPPLY * 100:.1f}%")
    lines.append(f"📁 Files: `weekly-{date_str}.json` + `.csv` | Ever-held: {len(sorted_ever):,} unique")
    lines.append(f"⏰ Shutdown in ~{hours_remaining:.0f}h (Aug 8 12:00 UTC)")

    print("\n" + "\n".join(lines))

    # Auto-push to GitHub
    repo_dir = os.path.dirname(__file__)
    try:
        subprocess.run(["git", "add", "-A"], check=True, cwd=repo_dir)
        date_label = now.strftime("%b %-d")
        msg = f"FUCKPEPE snapshot {date_label} ({len(sorted_holders):,} holders)"
        subprocess.run(["git", "commit", "-m", msg], check=True, cwd=repo_dir)
        subprocess.run(["git", "push", "origin", "main"], check=True, cwd=repo_dir, timeout=30)
        print("✅ Pushed to GitHub")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Git push failed: {e}")
    except subprocess.TimeoutExpired:
        print("⚠️ Git push timed out")


if __name__ == "__main__":
    main()
