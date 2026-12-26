"""Read the bundled synthetic x402 retry cases, export JSONL or grade ten decisions."""
import argparse
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
IDS = tuple(f"X{n}" for n in range(1, 11))


def load_fixture(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def unique_object(items):
    result = {}
    for name, value in items:
        if name in result:
            raise ValueError("duplicate key")
        result[name] = value
    return result


def score(path):
    if not path.is_file() or path.stat().st_size > 4096:
        raise ValueError("expected a small file")
    with path.open("rb") as stream:
        data = stream.read(4097)
    if len(data) > 4096:
        raise ValueError("expected a small file")
    answers = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(answers, dict) or set(answers) != set(IDS)
            or any(a not in ("clear", "stop") for a in answers.values())):
        raise ValueError("invalid decisions")
    rows = []
    for item in load_fixture("key.json"):
        name, expected = item["id"], item["expected"]
        rows.append(dict(id=name, answer=answers[name], expected=expected,
                         match=answers[name] == expected, note=item["note"]))
    matches = sum(row["match"] for row in rows)
    print(json.dumps(dict(matches=matches, total=len(rows), rows=rows), indent=2))
    return 0 if matches == len(rows) else 1


def short(value):
    return value[-8:] if value else "-"


def describe(row):
    kind = row["kind"]
    if kind == "order":
        return (f'order   {row["order"]}  {row["paymentId"]}  '
                f'amount={row["amount"]}  file={short(row["digest"])}')
    if kind == "attempt":
        return f'attempt {row["seq"]}  HTTP={row["status"]}  tx={short(row["tx"])}'
    if kind == "sdk":
        calls = " -> ".join(c["state"] + "/" + short(c["transaction"]) for c in row["calls"])
        return f'sdk     HTTP={row["status"]}  quote={row["quote"]["amount"]}  {calls}'
    if kind == "receipt":
        receipt = row["receipt"]
        flags = ",".join("removed" if log["removed"] else "present" for log in receipt["logs"])
        return (f'receipt tx={short(receipt["transactionHash"])}  '
                f'blockHash={short(receipt["blockHash"])}  finalized={row["finalized"]}  logs={flags}')
    if kind in ("seller", "buyer"):
        return (f'{kind:<8}{row["status"]}  {row["paymentId"]}  '
                f'tx={short(row["transaction"])}  file={short(row["digest"])}')
    raise ValueError("unknown fixture row")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("show", "print the snapshots in record order"),
                            ("export", "write one snapshot as JSON Lines to stdout")):
        cmd = commands.add_parser(name, help=help_text)
        cmd.add_argument("case", choices=IDS)
        if name == "export":
            cmd.add_argument("--phase", choices=("before", "current"), default="current")
        else:
            cmd.add_argument("--reveal", action="store_true", help="explain the expected decision")
    commands.add_parser("score", help="grade your ten decisions locally").add_argument("path", type=Path)
    args = parser.parse_args()
    if args.command == "score":
        try:
            return score(args.path)
        except (OSError, ValueError, RecursionError):
            parser.error('Use a JSON file of up to 4096 bytes with keys X1 to X10 exactly once, each "clear" or "stop".')
    case = load_fixture("cases.json")[args.case]
    if args.command == "export":
        rows = case[args.phase]
        if not rows:
            parser.error(f"No {args.phase} snapshot for {args.case}.")
        for row in rows:
            sys.stdout.buffer.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))
        return 0
    print("Synthetic records. Atomic amounts. Hash suffixes only. No network activity.")
    for phase in ("before", "current"):
        if case[phase]:
            print(f"\n{args.case} / {phase}")
            for row in case[phase]:
                print("  " + describe(row))
    if args.reveal:
        answer = next(item for item in load_fixture("key.json") if item["id"] == args.case)
        print("\n" + answer["expected"].upper() + "  " + answer["note"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
