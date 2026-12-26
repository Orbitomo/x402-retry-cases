# Ten x402 retry cases for your own checker

Would your script close a case if a retry returned HTTP 200 after the first settlement timed out? What if the finalized height changed but the same transfer was delivered?

Try these ten synthetic incidents, including one multi-order snapshot. No network, wallet, hosted model or payment is required. [Try the browser exercise](https://after402.pages.dev/challenge?via=github) or work locally with Node.js 22+.

## Running locally

1. Download this repository and run `node score.mjs --self-test`.
2. Give only `cases.json` and `task.txt` to your tool. Each case has a current array of records and may include a baseline. Keep the answer key separate.
3. Save a JSON object containing keys X1 to X10 and one lowercase value of "clear" or "stop" per key in `answers.json`.
4. Run `node score.mjs answers.json`. A complete match exits 0, a difference exits 1 and invalid input exits 2. Include paths relative to your current directory.

The exercise checks whether evidence is sufficient to close an incident in these fictional scenarios. Each order has one intended payment for one delivery. A stop can mean an explicit conflict, insufficient evidence or invalid input. A perfect score does not establish that a real-world payment succeeded.

These examples were created for [After 402](https://after402.pages.dev/?via=github), an independent $19 offline review kit. The paid kit contains capture and reconciliation software for your own records. These examples and the scorer work independently. If you already have reliable collection and checks, keep using them.

[How to review pending settlement](https://after402.pages.dev/settlement-pending?via=github) · [Debugging a 502 after payment](https://after402.pages.dev/x402-retry?via=github)

You may use, copy and adapt these synthetic cases and the scorer in your own testing. Do not submit secrets or customer data in public issues.
