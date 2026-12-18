"""Independent rule cases for parsing, vowel plans, and Foholon rendering."""
import unittest
import unicodedata
from copy import deepcopy
from unittest.mock import patch

from manchu_syriac.spelling import (A_BAR, DOT, E_BAR, O_MARK, explain_word,
                              morphology, parse_word, transcribe_word)


class FoholonParserTests(unittest.TestCase):
    def test_medials_and_tails_are_not_extra_core_syllables(self):
        cases = {"muwa": [("a", "w", "")], "buwa": [("a", "w", "")],
                 "booi": [("o", "", "oi")], "doobure": [("o", "", "o"), ("u", "", ""), ("e", "", "")],
                 "baoto": [("a", "", "o"), ("o", "", "")],
                 "iotiotio": [("o", "y", "")] * 3}
        for word, expected in cases.items():
            with self.subTest(word=word):
                self.assertEqual([(n.vowel, n.glide, n.tails) for n in parse_word(word).nuclei], expected)

    def test_digraphs_keep_original_source_spans(self):
        parsed = parse_word("g'uyembi")
        self.assertEqual((parsed.units[0].text, parsed.units[0].start, parsed.units[0].end), ("g'", 0, 2))
        self.assertEqual(parsed.units[parsed.nuclei[1].core].start, 4)
        self.assertEqual(parse_word("h’i").source, "h'i")

    def test_invalid_sequences_are_not_partially_converted(self):
        for word in ["", "buu", "ae", "mini\tbe", "bad@word", "lüü", "lioii"]:
            with self.subTest(word=word), self.assertRaises(ValueError):
                parse_word(word)
        with self.assertRaises(ValueError):
            explain_word("giyen", marking_root="gi")
        with self.assertRaises(ValueError):
            explain_word("beye", marking_root="ba")

    def test_ioi_and_literal_umlaut_are_one_vowel_without_selection(self):
        for word in ["nioi", "nü", "lioi", "lü", "Sioi", "sü"]:
            with self.subTest(word=word):
                self.assertEqual([n.vowel for n in parse_word(word).nuclei], ["ü"])
        # Constructed compound tests preserve the original source spans.
        parsed = parse_word("bagioito")
        self.assertEqual([n.vowel for n in parsed.nuclei], ["a", "ü", "o"])
        umlaut = parsed.nuclei[1]
        self.assertEqual((parsed.units[umlaut.start].start, parsed.units[umlaut.end - 1].end), (3, 6))
        self.assertEqual(transcribe_word("bagioito"), transcribe_word("bagüto"))
        self.assertEqual(explain_word("bagioito")["vowels"][2]["source_index"], 7)


class FoholonVowelPlanTests(unittest.TestCase):
    def check_words(self, cases, **options):
        for word, expected in cases.items():
            with self.subTest(word=word, options=options):
                output = transcribe_word(word, **options)
                self.assertEqual(output, unicodedata.normalize("NFC", expected))
                self.assertEqual(output, unicodedata.normalize("NFC", output))
                self.assertFalse(any("\u0730" <= c <= "\u0740" for c in output))

    def test_first_o_tracks_nuclei_not_tail_letters(self):
        self.check_words({"doko": "ܕܘ̇ܩ", "kooli": "ܩـܘܠܝ", "booi": "ܒـܘܝ",
                          "coogombi": "ܫـܘ̇ܥܡܒܝ", "doobonggo": "ܕـܘ̇ܒܥܥ",
                          "omo": "ܘ̇ܡ", "ombi": "ܘ̇ܡܒܝ", "simori": "ܣܝܡܘ̇ܪܝ",
                          # Constructed ao + to: falling o is not an o nucleus.
                          "baoto": "ܒـܘܛܘ̇"})
        for word in ["kooli", "booi"]:
            self.assertEqual(explain_word(word)["vowels"][0]["mark"], "")
            self.assertIn("explicit_oo", explain_word(word)["vowels"][0]["reasons"])
        self.assertEqual(explain_word("baoto")["vowels"][1]["mark"], DOT)

    def test_a_marking_distinguishes_harmony_changes_and_ambiguous_a(self):
        self.check_words({"ajige": "ܐ̄ܙܝܓ", "majige": "ܡ̄ܙܝܓ",
                          "cooha": "ܫـܘܚ", "dooha": "ܕـܘܚ",
                          "goidambi": "ܥܘ̇ܝܕ̄ܡܒܝ", "na": "ܢ̄", "ba": "ܒ",
                          "jaka": "ܙܩ", "baita": "ܒـܝܛ", "buya": "ܒܘܝܐ"})
        self.assertIn("a_e_ambiguity", explain_word("ajige")["vowels"][0]["reasons"])
        self.assertIn("a_harmony_change", explain_word("goidambi")["vowels"][1]["reasons"])

    def test_harmony_tracks_implied_vowels_and_skips_neutrals(self):
        # Constructed sequences isolate successive changes, including an
        # implied e in ge, an omitted second o, and an implied second a.
        for source, expected in {
            "bogegaba": [DOT, "", A_BAR, ""],
            "bofafoba": [DOT, A_BAR, "", A_BAR],
            "bofefefa": [DOT, E_BAR, "", A_BAR],
            "boogofa": [DOT, "", A_BAR],
            "boofafa": ["", "", ""],
            "būfa": ["", ""],
            "būfe": ["", E_BAR],
        }.items():
            with self.subTest(source=source):
                self.assertEqual([v["mark"] for v in explain_word(source)["vowels"]], expected)
        for neutral in ("i", "u", "ū", "v"):
            word = "bon" + neutral + "fafa"
            self.assertEqual([v["mark"] for v in explain_word(word)["vowels"]], [DOT, "", A_BAR, ""])

    def test_exempt_suffix_still_sets_the_following_harmony(self):
        # Constructed bo + giyan + la versus bo + kan. Only the former
        # lacks an o variant. A suffix-shaped string alone is insufficient.
        self.assertEqual(transcribe_word("bogiyanla", marking_root="bo"), "ܒܘ̇ܓܝـܢܠ")
        self.assertEqual(transcribe_word("bokan", marking_root="bo"), "ܒܘ̇ܩ̄ܢ")
        self.assertEqual(transcribe_word("bogiyan"), "ܒܘ̇ܓܝ̄ـܢ")
        self.assertEqual(transcribe_word("boha", marking_root="bo"), "ܒܘ̇ܚ")

    def test_source_endings_do_not_add_a_harmony_mark(self):
        self.check_words({"nota": "ܢܘ̇ܛ", "morisa": "ܡܘ̇ܪܝܨ", "losa": "ܠܘ̇ܨ̄",
                          "ohakū": "ܘ̇ܚܩܘ", "gocikangge": "ܥܘ̇ܫܝܩܥܓ",
                          "gūnire": "ܥܘܢܝܪ", "goidame": "ܥܘ̇ܝܕ̄ܡ",
                          "akūngge": "ܐܩܘܥܓ", "hūsutuleme": "ܚܘܣܘܬܘܠ̱ܡ"})

    def test_first_needed_e_and_global_consonant_evidence(self):
        self.check_words({"beye": "ܒ̱ܝܐ", "eme": "ܐ̱ܡ", "nure": "ܢܘܪ̱",
                          "deyen": "ܖܝـܢ", "bederembi": "ܒܖܪܡܒܝ",
                          "erdemungge": "ܐܪܖܡܘܥܓ", "sureken": "ܣܘܪܟܢ",
                          "gisurembi": "ܓܝܣܘܪ̱ܡܒܝ", "ibeburede": "ܝܒ̱ܒܘܪܖ",
                          # Constructed third-syllable ke distinguishes the word.
                          "bemeke": "ܒܡܟ"})
        self.assertEqual(explain_word("beye")["vowels"][0]["mark"], E_BAR)
        self.assertEqual(explain_word("beye")["vowels"][1]["mark"], "")

    def test_neutral_vowels_and_fixed_suffixes_do_not_establish_harmony(self):
        self.check_words({"begu": "ܒ̱ܓܘ", "beki": "ܒ̱ܟܝ", "sume": "ܣܘܡ",
                          "bime": "ܒܝܡ", "doome": "ܕـܘܡ", "tacime": "ܛܫܝܡ"})
        self.check_words({"emengge": "ܐ̱ܡܥܓ"}, marking_root="eme")
        self.assertEqual(explain_word("eme")["root"], "eme")
        self.assertEqual(explain_word("sume")["suffixes"], ["me"])
        self.check_words({"ergingge": "ܐ̱ܪܓܝܥܓ"})
        self.check_words({"ekiyehun": "ܐܟܝـܗܘܢ", "jibehun": "ܙܝܒܗܘܢ"})
        # Constructed word: a caller-supplied boundary licenses hun as
        # evidence; a matching final string alone does not.
        self.check_words({"behun": "ܒܗܘܢ"}, marking_root="be")
        self.check_words({"behun": "ܒ̱ܗܘܢ"})
        # A suffix-looking lexical word has no inferred me segmentation.
        self.assertEqual(explain_word("ulme")["analysis_basis"], "whole_lexical_word")
        self.assertTrue(any(p["mark"] == E_BAR for p in explain_word("ulme")["vowels"]))

    def test_medial_codas_can_supply_evidence_but_neutral_tails_cannot(self):
        self.check_words({"huwethi": "ܗܭܬܗܝ", "niyekje": "ܢܝـܟܙ",
                          "ekcin": "ܐܟܫܝܢ", "eik": "ܐ̱ܝܟ"})
        self.assertFalse(any(p["mark"] == E_BAR for p in explain_word("huwethi")["vowels"]))

    def test_grammatical_suffixes_only_mark_written_o(self):
        # Constructed combinations with explicit boundaries test the policy;
        # they are not offered as attested examples.
        for word, root in [("nirume", "niru"), ("nirure", "niru"), ("nomuha", "nomu"),
                           ("niruho", "niru"), ("beme", "be"), ("nirungge", "niru")]:
            for full in [False, True]:
                with self.subTest(word=word, full=full):
                    analysis = explain_word(word, marking_root=root, full_spelling=full)
                    suffix_vowels = [v for v in analysis["vowels"] if v["source_index"] >= len(root)]
                    self.assertTrue(suffix_vowels)
                    for vowel in suffix_vowels:
                        expected = DOT if vowel["vowel"] == "o" and vowel["keep_letter"] else ""
                        self.assertEqual(vowel["mark"], expected)
                    self.assertTrue(all("grammatical_harmony_exempt" in v["reasons"] for v in suffix_vowels))
        self.check_words({"nirume": "ܢܝܪܘܡ"}, marking_root="niru")
        self.assertEqual(explain_word("beme", marking_root="be")["vowels"][0]["mark"], E_BAR)
        self.check_words({"nirume": "ܢܝܪܘܡ", "girime": "ܓܝܪܝܡ", "ilime": "ܝܠܝܡ",
                          "ulhime": "ܘܠܗܝܡ", "ume": "ܘܡ", "goidaha": "ܥܘ̇ܝܕ̄ܚ",
                          "nomulara": "ܢܘ̇ܡܘܠ̄ܪ", "dosinara": "ܕܘ̇ܣܝܢ̄ܪ"})
        self.assertEqual(explain_word("ume")["analysis_basis"], "recorded_particle")

    def test_lexical_suffix_marks_require_noninherited_harmony(self):
        for full in [False, True]:
            with self.subTest(full=full):
                inherited = explain_word("sureken", full_spelling=full)
                self.assertEqual(inherited["suffix_roles"], ["lexical"])
                self.assertEqual(inherited["vowels"][-1]["mark"], "")
                independent = explain_word("gisurembi", full_spelling=full)
                self.assertEqual(independent["suffix_roles"], ["lexical", "grammatical"])
                self.assertEqual(independent["vowels"][2]["mark"], E_BAR)
                self.assertEqual(independent["vowels"][-1]["mark"], "")
        # Constructed ba+le+mbi: the lexical e does not follow root a.
        contrasted = explain_word("balembi", marking_root="ba")
        self.assertEqual(contrasted["vowels"][1]["mark"], E_BAR)
        self.assertIn("nonharmonic_lexical_vowel", contrasted["vowels"][1]["reasons"])

    def test_initial_diphthongs_keep_original_vowel_carriers(self):
        self.check_words({"ai": "ܐܝ", "ei": "ܐ̱ܝ", "ao": "ܐܘ", "eo": "ܐ̱ܘ",
                          "oo": "ܘܘ", "oi": "ܘ̇ܝ", "bai": "ܒـܝ", "bao": "ܒـܘ"})

    def test_medial_equivalence_w_and_terminal_retention(self):
        self.check_words({"wa": "ܭܐ", "we": "ܭ̱ܐ", "muwa": "ܡܭܐ", "juwe": "ܙܭ̱ܐ",
                          "u": "ܘ", "ū": "ܘ", "buda": "ܒܘܕ", "gūnin": "ܥܘܢܝܢ"})
        for a, b in [("bua", "buwa"), ("bia", "biya"), ("nie", "niye"), ("bonio", "boniyo")]:
            with self.subTest(pair=(a, b)):
                self.assertEqual(transcribe_word(a), transcribe_word(b))
        self.check_words({"biobiombi": "ܒܝܘ̇ܒܝـܡܒܝ", "bonio": "ܒܘ̇ܢܝܘ̇"})

    def test_final_n_vowel_marks_replace_native_vowel_letter_retention(self):
        self.check_words({"na": "ܢ̄", "ne": "ܢ̱", "no": "ܢܘ̇", "gene": "ܓܢ̱",
                          "hono": "ܚܘ̇ܢ̈", "nono": "ܢܘ̇ܢ̈", "dona": "ܕܘ̇ܢ̄"})
        for word, mark in [("na", A_BAR), ("ne", E_BAR), ("hono", O_MARK)]:
            with self.subTest(word=word):
                vowel = explain_word(word)["vowels"][-1]
                self.assertEqual(vowel["mark"], mark)
                self.assertFalse(vowel["keep_letter"])
                self.assertIn("final_open_n", vowel["reasons"])
        self.check_words({"na": "ܢ̄ܐ", "ne": "ܢ̱ܐ", "hono": "ܚܘ̇ܢܘ̇"}, full_spelling=True)
        # Closed n, medials and diphthongs do not trigger final open-n marking.
        self.check_words({"non": "ܢܘ̇ܢ", "nomhon": "ܢܘ̇ܡܚܢ", "nai": "ܢـܝ",
                          "niya": "ܢܝܐ", "nuwa": "ܢܭܐ", "muwa": "ܡܭܐ"})
        for word in ["non", "nomhon", "nai", "niya", "nuwa"]:
            self.assertFalse(any("final_open_n" in v["reasons"] for v in explain_word(word)["vowels"]))

    def test_final_n_marks_survive_grammatical_and_inherited_harmony(self):
        # Constructed endings exercise both roles with and without written o.
        data = deepcopy(morphology())
        for role in ["grammatical", "lexical"]:
            for suffix in ("na", "ne", "no"):
                data["suffixes"][suffix] = {"harmonic": True, "role": role}
            with patch("manchu_syriac.spelling.morphology", return_value=data):
                for word, expected in [("bana", A_BAR), ("bene", E_BAR), ("bono", O_MARK), ("bino", DOT)]:
                    for full in (False, True):
                        with self.subTest(word=word, role=role, full=full):
                            vowel = explain_word(word, marking_root=word[:2], full_spelling=full)["vowels"][-1]
                            self.assertEqual(vowel["mark"], DOT if full and word.endswith("no") else expected)
                            self.assertIn("final_open_n", vowel["reasons"])

    def test_only_word_final_n_receives_the_presence_mark(self):
        self.check_words({"gene": "ܓܢ̱", "genecina": "ܓܢܫܝܢ̄", "bicina": "ܒܝܫܝܢ̄"})
        analysis = explain_word("genecina")
        self.assertEqual(analysis["suffix_roles"], ["grammatical"])
        self.assertEqual([v["mark"] for v in analysis["vowels"]], ["", "", "", A_BAR])
        # Constructed: extending the word removes the former final-n mark.
        self.assertNotIn(A_BAR, transcribe_word("bicinambi", marking_root="bi"))
        self.assertEqual(transcribe_word("bikina", marking_root="bi"), "ܒܝܟܝܢ̄")

    def test_consonants_follow_surface_vowels_in_their_own_syllables(self):
        self.check_words({"tuktan": "ܬܘܟܛܢ", "uthai": "ܘܬܚـܝ", "faksikan": "ܦܩܣܝܩܢ",
                          "duka": "ܖܘܩ", "duwa": "ܖܭܐ", "ag": "ܐܔ", "ang": "ܐܥ"})

    def test_full_spelling_respects_closed_a_e_and_diphthongs(self):
        self.check_words({"ba": "ܒ̄ܐ", "be": "ܒ̱ܐ", "bab": "ܒ̄ܒ", "beb": "ܒ̱ܒ",
                          "bai": "ܒ̄ـܝ", "bao": "ܒ̄ـܘ", "kooli": "ܩـܘܠܝ",
                          "beye": "ܒ̱ܐܝ̱ܐ"}, full_spelling=True)

    def test_intrinsic_tildes_move_away_from_lower_e_bar(self):
        self.check_words({"še": "ܫ̱̃", "že": "ܙ̱̃ܐ", "šu": "ܫ̰ܘ", "p": "ܦ݁"})
