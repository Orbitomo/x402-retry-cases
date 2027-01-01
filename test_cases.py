"""Cross-check the two offline scorers and all synthetic exports with Python and Node."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
KEY = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
CORRECT = {item["id"]: item["expected"] for item in KEY}
REPLAY = [sys.executable, str(ROOT / "replay.py")]


def run_cli(*args, cwd=None):
    return subprocess.run(args, capture_output=True, cwd=cwd, timeout=15)


class RetryCases(unittest.TestCase):
    def test_snapshots(self):
        self.assertEqual(set(CASES), {f"X{i}" for i in range(1, 11)})
        self.assertEqual(set(CASES), set(CORRECT))
        self.assertEqual(len(KEY), 10)
        for case, snapshots in CASES.items():
            with self.subTest(case=case):
                self.assertTrue(snapshots["current"])
                result = run_cli(*REPLAY, "show", case, "--reveal")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(CORRECT[case].upper().encode(), result.stdout)
                for phase in ("before", "current"):
                    data = run_cli(*REPLAY, "export", case, "--phase", phase)
                    expected = snapshots[phase]
                    self.assertEqual(data.returncode, 0 if expected else 2)
                    self.assertNotIn(b"\r", data.stdout)
                    self.assertEqual([json.loads(line) for line in data.stdout.splitlines()], expected)

    def check_score(self, body, code):
        with tempfile.TemporaryDirectory() as work:
            (Path(work) / "answers.json").write_bytes(body.encode())
            py = run_cli(*REPLAY, "score", "answers.json", cwd=work)
            js = run_cli("node", str(ROOT / "score.mjs"), "answers.json", cwd=work)
            for output in (py, js):
                self.assertEqual(output.returncode, code, output.stderr)
            if code == 2:
                self.assertEqual((py.stdout, js.stdout), (b"", b""))
            else:
                report = json.loads(py.stdout)
                self.assertEqual(report, json.loads(js.stdout))
                self.assertEqual((report["matches"], report["total"]), (10 - code, 10))

    def test_three_retries(self):
        command = (sys.executable, str(ROOT / "compare_retries.py"))
        with tempfile.TemporaryDirectory() as work:
            out = run_cli(*command, "--json", "--export", "three inputs", cwd=work)
            self.assertEqual(out.returncode, 0, out.stderr)
            rows = json.loads(out.stdout)["examples"]
            self.assertEqual([r["case"] for r in rows], ["X2", "X5", "X10"])
            self.assertEqual([r["atomicTotal"] for r in rows], [30000, 15000, None])
            self.assertEqual([r["transferCount"] for r in rows], [2, 1, None])
            self.assertEqual([r["removedLogLines"] for r in rows], [[], [], [3]])
            self.assertEqual(run_cli(*command, "--export", "three inputs", cwd=work).returncode, 2)
            for r in rows:
                exact = run_cli(*REPLAY, "export", r["case"])
                self.assertEqual(exact.returncode, 0)
                self.assertEqual((Path(work) / "three inputs" / r["file"]).read_bytes(), exact.stdout)

    def test_correct(self):
        self.check_score(json.dumps(CORRECT), 0)

    def test_one_wrong(self):
        self.check_score(json.dumps({**CORRECT, "X2": "clear"}), 1)

    def test_invalid(self):
        valid = json.dumps(CORRECT)
        for name, body in {
            "missing": "{}",
            "extra": json.dumps({**CORRECT, "X11": "stop"}),
            "unexpected value": json.dumps({**CORRECT, "X2": "retry"}),
            "duplicate": '{"X1":"clear",' + valid[1:],
            "oversize": valid + " " * 4096,
            "array": "[]",
            "invalid JSON": "{"
        }.items():
            with self.subTest(name=name):
                self.check_score(body, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
