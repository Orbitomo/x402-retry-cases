"""Compare three fixed x402 retry examples offline. Only the bundled synthetic data is accepted."""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
# These are the exact LF-terminated exports used in the public comparison.
EXPORTS = {
    "X2": "ad12491fc5b38244e3674ec7d793bb85a8328e48959c8ffead145e8513b9c52e",
    "X5": "e237ac8e80bf62fc3541dff92cae390d9de39ab49c465536a11295d237cd4c21",
    "X10": "c445b8697a33c90e85b8f95206050b3c25ba39bf45d61207144a84815963ce08",
}


def distinct_pairs(items):
    data = dict(items)
    if len(data) != len(items):
        raise ValueError("Duplicate JSON key. Use the original cases.json.")
    return data


def compare(name, rows):
    payload = b"".join((json.dumps(r, separators=(",", ":")) + "\n").encode() for r in rows)
    if hashlib.sha256(payload).hexdigest() != EXPORTS[name]:
        raise ValueError(f"{name} differs from the published example. Restore cases.json first.")

    # Each pinned receipt has a single synthetic Transfer log. Full hashes identify
    # the transactions. Short suffixes are for display only.
    sdk = next(r for r in rows if r["kind"] == "sdk")
    refs = [call["transaction"] for call in sdk["calls"]]
    receipts = [(i, r["receipt"]) for i, r in enumerate(rows, 1) if r["kind"] == "receipt"]
    removed = [i for i, r in receipts if any(log["removed"] for log in r["logs"])]
    transfers = {(r["transactionHash"], log["logIndex"]) for _, r in receipts for log in r["logs"]}
    count = None if removed else len(transfers)
    row = {"case": name, "http": sdk["status"], "references": refs, "transactions": len(set(refs)),
           "receiptLines": [i for i, _ in receipts], "removedLogLines": removed,
           "transferCount": count, "atomicTotal": None if removed else sum(
               int(r["logs"][0]["data"], 16) for _, r in receipts),
           "file": f"{name}-current.jsonl", "sha256": EXPORTS[name]}
    return row, payload


def run():
    source = ROOT / "cases.json"
    if not source.is_file() or source.stat().st_size > 256 * 1024:
        raise ValueError("Use the original cases.json beside this command.")
    cases = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=distinct_pairs)
    return [compare(case, cases[case]["current"]) for case in EXPORTS]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the comparison as JSON")
    parser.add_argument("--export", type=Path, metavar="NEW_FOLDER",
                        help="create one new folder for all three JSONL inputs, with no overwrites")
    args = parser.parse_args()
    try:
        checks = run()
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        parser.error("Expected the three original examples in cases.json. Restore the matching files.")
    if args.export is not None:
        try:
            args.export.mkdir(mode=0o700)
        except OSError:
            parser.error("Choose a new directory with a writable parent. Existing folders are never reused.")
        try:
            for row, payload in checks:
                with (args.export / row["file"]).open("xb") as out:
                    out.write(payload)
        except OSError:
            parser.error("Incomplete export. Discard the partial folder and choose a fresh destination.")

    results = [r for r, _ in checks]
    if args.json:
        print(json.dumps({"synthetic": True, "network": "eip155:84532", "examples": results}, indent=2))
        return
    print("Offline examples  /  Base Sepolia  /  synthetic USDC in atomic units")
    print("Case   HTTP   SDK transaction ends   Receipt lines   Transfer logs")
    for r in results:
        refs = " -> ".join(ref[-6:] for ref in r["references"])
        lines = ", ".join(map(str, r["receiptLines"]))
        text = ("STOP - removed log on line " + str(r["removedLogLines"][0])
                if r["removedLogLines"] else f'{r["transferCount"]}  (total {r["atomicTotal"]})')
        print(f'{r["case"]:<6} {r["http"]:<6} {refs:<22} {lines:<15} {text}')
    print("\nX2 and X5 both end at HTTP 200. Only X2 records two transfers.")
    print("A removed log in X10 leaves the amount unknown.")
    if args.export is not None:
        print("Saved three synthetic JSONL files. Compare your retry handler against each one.")
    print("Compare the free file check with recorded kit results.")
    print("https://after402.pages.dev/compatibility#two-checks")


if __name__ == "__main__":
    main()
