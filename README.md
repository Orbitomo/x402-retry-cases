# x402 retry cases

A resource request times out after settlement. You try again, get **HTTP 200** and receive the file. Did the buyer pay once or twice?

[Run the ten cases in your browser](https://after402.pages.dev/challenge?via=github) · [Download the practice pack](https://github.com/Orbitomo/x402-retry-cases/releases/download/v1.0.0/x402-retry-cases-1.0.0.zip) · [Windows and Linux checks](https://github.com/Orbitomo/x402-retry-cases/actions/workflows/check.yml)

This is a free set of synthetic x402 incidents for testing a retry handler, settlement review script or incident runbook. The snapshots use a simplified evidence format. They never contact a facilitator or a blockchain. No wallet, sign-up, API key or package installation is required.

## Did an x402 retry charge twice?

[Compare X2 and X5 in one tab](https://after402.pages.dev/compatibility?via=github#two-checks). Both retries end in HTTP 200. In X2, look for two matching transfers in different receipts. In X5, both attempts point to a single transaction.

| Input | Free format check | Recorded Recovery Kit result | Receipt evidence in atomic units |
| --- | --- | --- | --- |
| X2 | READY | BLOCK · exit 1 | Lines 3 and 4 · two transfers total 30,000 |
| X5 | READY | PASS · exit 0 | Line 3 · 15,000 referenced twice |
| X10 | RECEIPT | No verdict · exit 2 | Line 3 · removed log. Unknown total |

The free check runs in your browser. The kit results were recorded offline on the exact sample files. Save a JSONL example to compare your own script. You can spot the malformed input in X10 without buying anything.

## Run three retries from a clone

From the repository root, use Python 3.9 or later. Windows users can use `py -3` in place of `python3`. No packages, account or network needed.

```sh
python3 compare_retries.py
```

The command checks three fixed snapshots from `cases.json`. It uses full transaction hashes and prints short endings for readability. It cannot decide a live payment. Run `python3 compare_retries.py --json` to get the full references, export digests and a null total for X10.

To test your own code, run `python3 compare_retries.py --export retry-inputs`. This creates a new folder with the same three JSONL files you can save in the browser. Choose a fresh name if it exists. In CI, a successful command means the examples ran, including the intended stops. The recorded product verdicts are separate.

The [original practice pack](https://github.com/Orbitomo/x402-retry-cases/releases/tag/v1.0.0) still uses `replay.py`. The comparison command is in the current repository.

For a 502 after payment, [inspect the response](https://after402.pages.dev/x402-retry?via=github) with the free examples. For a timeout, [trace the two attempts](https://after402.pages.dev/retry-timeout?via=github) before retrying. Keep real records on your machine.

If your last export looks clean, compare the [three-snapshot example](https://after402.pages.dev/?via=github#history). The middle export changes the receipt. The separate [Recovery Kit · USD 19 once](https://after402.pages.dev/?via=github#kit) checks that history on your own supported JSON Lines exports. [Check compatibility locally](https://after402.pages.dev/compatibility?via=github) first. The exercises here stay free.

Earlier offline copies may say that checkout is closed. That message came from the offline build. See the [current product page](https://after402.pages.dev/?via=github#kit) for availability and terms. No checkout runs inside the free ZIP.

## Pick the version that fits your workflow

| What you want to do | Download | First step |
| --- | --- | --- |
| Work in a browser, including offline | [Free browser tools 1.4.0 · Guide r3](https://after402.pages.dev/after402-free.zip) | Extract the ZIP and open `challenge.html` |
| Test a script or export JSON Lines | [Python and Node.js practice pack](https://github.com/Orbitomo/x402-retry-cases/releases/download/v1.0.0/x402-retry-cases-1.0.0.zip) | Extract the ZIP and run `python3 replay.py show X2` |

Both include the same ten synthetic cases. The browser download also includes `demo.html` for inspecting a response and `compatibility.html` for checking a file locally before considering the paid kit. [Try the file check online](https://after402.pages.dev/compatibility?via=github). Keep real records private. [Verify the current free ZIP](https://after402.pages.dev/start#check).

**Try X2 without a script.** Mark the case in [the browser exercise](https://after402.pages.dev/challenge?via=github), reveal the result and save `X2-current.jsonl`. Run the free format check on that file. The structure passes even though the two transfers stop the incident from closing. The optional kit checks the order against the evidence.

Have a payment response but no export? [Prepare a one-order checklist](https://after402.pages.dev/order-worksheet?via=github). A manual draft stays unverified. If a receipt is missing, [test a fixed public example](https://after402.pages.dev/node-check?via=github) before using a provider with private transaction references. The page accepts saved replies and never contacts the node. Your provider may charge for reads.

[Guide r3 on GitHub](https://github.com/Orbitomo/x402-retry-cases/releases/tag/after402-free-v1.4.0-r3) · [Earlier Guide r2](https://github.com/Orbitomo/x402-retry-cases/releases/tag/after402-free-v1.3.0-r2) · [Original 1.3.0 archive and earlier downloads](https://github.com/Orbitomo/x402-retry-cases/releases/tag/after402-free-v1.3.0). Use the free application for your own evaluation and internal testing under its included notice. The separate practice cases and scorers retain their testing permissions.

## Follow a retry through two receipts

From the extracted folder, run this with Python 3.10+ (use `python` on Windows).

```sh
python3 replay.py show X2
```

Look at the end of each transaction hash in the output.

```text
sdk     HTTP=200  quote=15000  pending/0000021e -> success/0000021f
receipt tx=0000021e  blockHash=00002382  finalized=80  logs=present
receipt tx=0000021f  blockHash=00002382  finalized=80  logs=present
```

The two receipts in X2 each record a 0.015 USDC transfer. The final HTTP response only mentions the second one. Compare this with X1, where two attempts refer to one transfer, and X7, where the buyer received different bytes. The display shortens hashes so you can scan the examples. Use the full values in the JSON for any comparisons.

Read the three annotated traces with downloadable JSON Lines examples.

- [English · What to check after an x402 timeout](https://after402.pages.dev/retry-timeout?via=github)
- [日本語 · x402の再試行で二重決済を見分ける](https://after402.pages.dev/retry-timeout-ja?via=github)
- [Español · Cómo detectar un cobro duplicado al reintentar un pago x402](https://after402.pages.dev/retry-timeout-es?via=github)
- [简体中文 · x402 超时重试后，如何排查重复扣款](https://after402.pages.dev/retry-timeout-zh?via=github)

## Test your own code

1. Give your checker only `cases.json` and `task.txt`. Keep `key.json` separate. Each case has a `current` array. A nonempty `before` array is the earlier cumulative snapshot of the same incident. A case can contain multiple orders.
2. To work with one snapshot at a time, stream the records into your own parser. The following commands write to standard output. An absent baseline exits with code 2.

```sh
python3 replay.py export X1 --phase before
python3 replay.py export X1 --phase current
```

3. Save your decisions in `answers.json`, a single UTF-8 JSON object up to 4096 bytes long with exactly one key per case from X1 to X10. Use lowercase `"clear"` or `"stop"`. Each order calls for one payment and one matching delivery. Stop the whole case if any order has conflicting or insufficient evidence.
4. Run **either** scorer. Python and Node.js 22+ give the same report. Exit code 0 means all ten decisions match, 1 means a different decision, and 2 means invalid input.

```sh
python3 replay.py score answers.json
node score.mjs answers.json
```

To see a reference decision and explanation, run `python3 replay.py show X7 --reveal`. To check the installation, run `node score.mjs --self-test`. If both runtimes are installed, `python3 test_cases.py` checks all exports and compares the two scorers.

## Check a hosted example

The extracted pack runs entirely offline. The repository also includes a separate, optional [guide check](tools/check_guides.py). From a clone, run `python3 tools/check_guides.py` to compare the four hosted guides and their JSON Lines downloads with the local fixtures over HTTPS. It sends no local records.

If you fetch these examples with Python's default `urllib` settings, Cloudflare Pages can return HTTP 403 with error 1010. [Cloudflare recommends identifying your application](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/) in the User-Agent header. The check uses its own name. You can also use the release ZIP and export the same files locally.

## Limits and reuse

The fixtures include fictional evidence of attempts, SDK calls, transfer receipts and buyer and seller records. They use the Base Sepolia network identifier. They do not represent live transactions. A perfect score only tells you how your checker handled these ten incidents.

You may use, copy and adapt these synthetic cases and the scorers in your own testing. Keep credentials, payment signatures and customer records out of public issues.

Orbitomo made these exercises for [After 402](https://after402.pages.dev/?via=github#kit), an independent offline kit for capturing and reconciling your own records (USD 19 once). The practice pack works on its own.

More examples · [Review a pending settlement](https://after402.pages.dev/settlement-pending?via=github) · [Investigate a 502 after payment](https://after402.pages.dev/x402-retry?via=github)

## If the delivery is an IPFS CAR file

Payment can settle while the delivered archive still lacks a block. [Check your CARv1 files](https://orbitomo-fieldwork.pages.dev/car-weave/inspect) against trusted roots or [download the free receiver](https://orbitomo-fieldwork.pages.dev/car-weave/CAR-Weave-Free-1.2.0-r3.zip) and open `first-read.html`.

[Try swapping two 544-byte ZIPs](https://orbitomo-fieldwork.pages.dev/car-weave/check-zip#two-desks). East and West each lack two parts, but only one part is missing at both ends. [Get all four cases on GitHub](https://github.com/Orbitomo/ipfs-car-handoff-cases#readme) or use the [disk exercise](https://orbitomo-fieldwork.pages.dev/car-weave/check-zip#station). The receiver and [size estimate](https://orbitomo-fieldwork.pages.dev/car-weave/size-check) are free. The optional [Sender Kit](https://orbitomo-fieldwork.pages.dev/car-weave/#preview) compares replies and prepares separate corrections for USD 29 once.
