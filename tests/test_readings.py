"""User-directed readings, input boundaries and particles."""
from pathlib import Path
import tempfile
import unittest

from manchu_syriac import (explain_text, load_preferences, transcribe, transcribe_text,
                           transcribe_word)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ReadingTests(unittest.TestCase):
    def test_preferences(self):
        prefs = load_preferences(EXAMPLES / "preferences.json")
        text = "Paris i Paris o si si siyan šeng API i London ciyanši Cheng"
        result = explain_text(text, preferences=prefs, strict=True)
        self.assertEqual(result["syriac"],
                         "ܦ݁̄ܐܪܝܝ ܦ݁ܪ̣ܣܘ̇ ܣܝ ܣ̤ܝ ܣܝـܢ ܫ̱̃ܥ API ܝ ܠܘ̇ܢܕܘ̇ܢ ܫܝ̄ـܢܫ̰ܝ ܫ̱ܥ")
        for token in result["tokens"]:
            self.assertEqual(text[token["start"]:token["end"]], token["input"])
        self.assertEqual(result["tokens"][0]["mode"], "phonetic")
        self.assertEqual(result["tokens"][2]["mode"], "custom")
        self.assertFalse(result["warnings"])
        self.assertEqual(transcribe_text("Paris i Paris", preferences=prefs, preserve_terms=["Paris"]),
                         "Paris ܝ Paris")

    def test_term_scope_and_spacing(self):
        prefs = {"foreign_default": "preserve", "foreign_words": {"New": {}, "New York": {}, "D": {}}}
        self.assertEqual(transcribe_text("New York i", preferences=prefs), "New York ܝ")
        self.assertEqual(transcribe_text("Newa", preferences=prefs), transcribe_word("Newa"))
        self.assertEqual(transcribe_text("new", preferences=prefs), transcribe_word("new"))
        self.assertEqual(transcribe_text("D'Arcy", preferences=prefs), "D'Arcy")
        self.assertEqual(transcribe_text("g'a", preserve_terms=["g"]), transcribe_word("g'a"))
        phrase = "siyan  šeng"
        self.assertEqual(transcribe_text(phrase, preferences={"foreign_words": {phrase: {"mode": "naturalized"}}}),
                         transcribe_text(phrase))

    def test_defaults_require_selection(self):
        prefs = {"foreign_default": "full", "foreign_words": {"Siyan": {}}}
        self.assertEqual(transcribe_text("Siyan siyan", preferences=prefs), "ܣܝ̄ـܢ ܣܝـܢ")
        self.assertEqual(transcribe_text("Siyan siyan", full_spelling_terms=["Siyan"]), "ܣܝ̄ـܢ ܣܝـܢ")
        self.assertEqual(transcribe_text("Siyan", preferences={**prefs, "foreign_default": "naturalized"}),
                         "ܣܝـܢ")

    def test_custom_does_not_change_with_profile(self):
        prefs = {"foreign_words": {"Paris": {"mode": "custom", "syriac": "ܦ݁ܪ̣ܣ"},
                                   "X": {"mode": "custom", "syriac": "ܢ̄", "omitted_final": True}}}
        self.assertEqual(transcribe_text("Paris i X o", preferences=prefs), "ܦ݁ܪ̣ܣܝ ܢ̄ـܘ")
        self.assertEqual(transcribe_text("Paris i X o", preferences=prefs, profile="compatibility"),
                         "ܦ݁ܪ̣ܣܝ ܢ̄ܘܘ")

    def test_chinese_selections(self):
        prefs = load_preferences(EXAMPLES / "loans.json")
        self.assertEqual(transcribe_text("sy ši niyangzi ciyanši", preferences=prefs),
                         "ܣ̤ܝ ܫ̰ܝ ܢܝ̄ـܥܕ݂ܝ ܫܝ̄ـܢܫ̰ܝ")
        result = transcribe_text("sy ši niyangzi ciyanši", preferences=prefs, mark_optional_apical=True)
        self.assertEqual(result.count("\u0324"), 4)
        self.assertEqual(transcribe_text("si", chinese_syllables=["si"]), "ܣ̤ܝ")
        self.assertEqual(transcribe_text("si"), "ܣܝ")
        self.assertEqual(transcribe_text("Sioi i"), transcribe_text("Sü i"))

    def test_invalid_preferences(self):
        for spec in ({"mode": "typo"}, {"mode": "custom"}, {"mode": "custom", "syriac": "Paris"},
                     {"mode": "custom", "syriac": "ܒ\u202e"}, {"mode": "phonetic"},
                     {"mode": "preserve", "reading": "pari"}, {"parts": [{"latin": "Pa"}]}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                explain_text("Paris", preferences={"foreign_words": {"Paris": spec}})
        occurrence = {"term": "Paris", "occurrence": 1, "mode": "preserve"}
        for prefs in ([], {"occurrences": [occurrence] * 2}, {"foreign_default": "unknown"},
                      {"occurrences": [{**occurrence, "occurrence": 0}]}, {"foreign": {}}):
            with self.subTest(prefs=prefs), self.assertRaises(ValueError):
                explain_text("", preferences=prefs)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text('{"foreign_words":{"si":{}, "si":{}}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_preferences(path)

    def test_particle_boundaries(self):
        self.assertEqual(transcribe_text("bi o, seme o?"), "ܒܝܘ̇، ܣܡـܘ؟")
        self.assertEqual(transcribe_text("bi o i"), "ܒܝܘ̇ܝ")
        self.assertEqual(transcribe_text("bi\ti\nbi\u00a0i"), "ܒܝ\tܝ\nܒܝܝ")
        self.assertEqual(transcribe_text("bi be bi de bi ci bi ni bi kai"), "ܒܝܒ ܒܝܖ ܒܝܫܝ ܒܝܢܝ ܒܝ ܩـܝ")
        self.assertEqual(transcribe_word("be"), "ܒ̱")
        self.assertEqual(transcribe_text("be"), "ܒ")
        self.assertEqual(transcribe("bi o"), "ܒܝܘ̇")
        with self.assertRaises(ValueError):
            transcribe("bi\to")

    def test_unknowns(self):
        report = explain_text("API buu o")
        self.assertEqual(report["syriac"], "API buu ܘ̇")
        self.assertEqual(report["warnings"][0]["start"], 4)
        with self.assertRaisesRegex(ValueError, "character 4"):
            transcribe_text("API buu o", strict=True)
        with self.assertRaises(ValueError):
            transcribe_text("buu", full_spelling_terms=["buu"])

    def test_warning_survives_local_reading(self):
        prefs = {"foreign_words": {"X": {"mode": "naturalized", "reading": "meterakū"}}}
        report = explain_text("bi X", preferences=prefs)
        self.assertEqual(report["warnings"][0]["start"], 3)
        self.assertEqual(report["warnings"][0]["input"], "X")
