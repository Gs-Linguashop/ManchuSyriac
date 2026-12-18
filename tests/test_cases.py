"""Portable input/output examples and internal consistency checks."""
import json
from pathlib import Path
import unicodedata
import unittest

from manchu_syriac import explain_text, explain_word, load_preferences, transcribe_text, transcribe_word
from manchu_syriac.spelling import morphology

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
PROFILES = ("default", "compatibility")


class ReferenceTests(unittest.TestCase):
    def test_reference_cases(self):
        cases = json.loads((ROOT / "tests/cases.json").read_text("utf-8"))
        seen = set()
        for case in cases:
            value, kind, opts = case["input"], case["kind"], case.get("options", {})
            key = (kind, value, json.dumps(opts, sort_keys=True))
            self.assertNotIn(key, seen)
            seen.add(key)
            self.assertEqual(set(case["expected"]), set(PROFILES))
            self.assertTrue(case["rule"])
            for profile in PROFILES:
                with self.subTest(input=value, kind=kind, profile=profile, opts=opts):
                    report = {"text": explain_text, "word": explain_word}[kind](value, profile=profile, **opts)
                    result = report["syriac"]
                    self.assertEqual(result, case["expected"][profile])
                    self.assertEqual(result, unicodedata.normalize("NFC", result))
                    for name, expected in case.get("analysis", {}).items():
                        self.assertEqual(report[name], expected)
                    if profile == "compatibility":
                        self.assertNotRegex(result, "[ـܭ]")
        self.assertGreaterEqual(len(seen), 286)

    def test_morphology(self):
        data = morphology()
        self.assertEqual(data["schema_version"], 1)
        for suffix in data["suffixes"].values():
            self.assertIn(suffix["role"], {"grammatical", "lexical"})
            self.assertIs(type(suffix["harmonic"]), bool)
        for word, record in data["words"].items():
            with self.subTest(word=word):
                self.assertEqual(record["root"] + "".join(record["suffixes"]), word)
                self.assertTrue(set(record["suffixes"]) <= data["suffixes"].keys())
                report = explain_word(word)
                self.assertEqual(report["analysis_basis"], "recorded_analysis")
                self.assertEqual(report["suffixes"], record["suffixes"])
                self.assertEqual(report["root"], record["root"])
                self.assertEqual("warning" in report, record.get("status") == "tentative")
        for word in data["particles"]:
            self.assertEqual(explain_word(word)["suffix_roles"], ["particle"])
        for word, parts in data["attached_particles"].items():
            for profile in PROFILES:
                self.assertEqual(transcribe_word(word, profile=profile),
                                 transcribe_text(parts["stem"] + " " + parts["particle"], profile=profile))

    def test_decision_trace(self):
        final = explain_word("genecina")["vowels"][-1]
        self.assertCountEqual(final["reasons"], ["grammatical_harmony_exempt", "final_open_n"])
        self.assertEqual(final["mark"], "\u0304")
        self.assertIn("compatible_glide", explain_word("deyen", profile="compatibility")["vowels"][-1]["reasons"])
        self.assertTrue(explain_word("semeo")["attachments"][0]["uses_tail"])
        self.assertFalse(explain_word("bio")["attachments"][0]["uses_tail"])
        self.assertTrue(explain_text("meterakū")["warnings"])
        with self.assertRaises(ValueError):
            explain_text("", profile="compact")

    def test_preface(self):
        source = (EXAMPLES / "preface.latin.txt").read_text("utf-8")
        prefs = load_preferences(EXAMPLES / "preface.json")
        sections = (ROOT / "README.md").read_text("utf-8").split("## 样例文本\n")[1].split("\n### ")
        self.assertEqual(sections[-3].replace(" （转写）", "", 1).strip(), source.strip())
        for profile in PROFILES:
            expected = (EXAMPLES / f"preface.{profile}.txt").read_text("utf-8")
            report = explain_text(source, preferences=prefs, profile=profile, strict=True)
            self.assertEqual(report["warnings"], [])
            self.assertEqual(report["syriac"], expected)
            if profile == "default":
                self.assertEqual(sections[-2].replace(" (ܦܘ̇ܚܠܢ ܗܪܓܢ)", "", 1).strip(), expected.strip())
