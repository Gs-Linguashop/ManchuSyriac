"""Use the public module entry point, including UTF-8 stream boundaries."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, stdin=b"", status=0):
    run = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "manchu_syriac", *args],
                         cwd=ROOT, input=stdin, capture_output=True)
    if run.returncode != status:
        raise AssertionError((run.returncode, run.stderr.decode("utf-8")))
    return run.stdout.decode("utf-8"), run.stderr.decode("utf-8")


class CliTests(unittest.TestCase):
    def test_utf8(self):
        self.assertEqual(run_cli("booi")[0], "ܒـܘܝ\n")
        self.assertEqual(run_cli("--profile", "compatibility", "booi")[0], "ܒܘܘܝ\n")
        self.assertEqual(run_cli(stdin="Sü i\r\nsemeo".encode("utf-8-sig"))[0], "ܣܝܘܝ\r\nܣܡـܘ")

    def test_reports(self):
        report = json.loads(run_cli("--word", "--root", "gene", "--explain", "genecina")[0])
        self.assertEqual(report["analysis_basis"], "explicit_root")
        self.assertEqual(report["syriac"], "ܓܢܫܝܢ̄")
        report = json.loads(run_cli("--explain", "bi o")[0])
        self.assertTrue(report["tokens"][-1]["joined"])
        self.assertEqual(run_cli("--word", "--particle", "o", "bio")[0], "ܒܝܘ̇\n")
        self.assertEqual(run_cli("--chinese-syllable", "si", "si")[0], "ܣ̤ܝ\n")

    def test_foreign_terms(self):
        self.assertEqual(run_cli("--preferences", "examples/preferences.json", "Paris Paris")[0],
                         "ܦ݁̄ܐܪܝ ܦ݁ܪ̣ܣ\n")
        self.assertEqual(run_cli("--foreign", "Paris", "--foreign-default", "preserve", "Paris i")[0],
                         "Paris ܝ\n")

    def test_input_files(self):
        with TemporaryDirectory() as tmp:
            src, dest = Path(tmp) / "source.txt", Path(tmp) / "result.txt"
            src.write_bytes(b"bi o\r\n")
            self.assertEqual(run_cli("--input", src, "--output", dest), ("", ""))
            self.assertEqual(dest.read_bytes(), "ܒܝܘ̇\r\n".encode("utf-8"))
            run_cli("--input", src, "--output", src, status=2)
            self.assertEqual(src.read_bytes(), b"bi o\r\n")

    def test_errors(self):
        output, warning = run_cli("buu")
        self.assertEqual(output, "buu\n")
        self.assertIn("buu", warning)
        for args in (("--strict", "buu"), ("--root", "bi", "bicina"),
                     ("--word", "--foreign", "Paris", "Paris"), ("--profile", "compact", "bi")):
            with self.subTest(args=args):
                output, error = run_cli(*args, status=2)
                self.assertFalse(output)
                self.assertIn("error:", error)
