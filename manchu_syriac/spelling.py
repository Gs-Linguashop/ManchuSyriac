"""Foholon spelling of Möllendorff Latin, with source positions and vowel decisions."""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .particles import split_particles

MORPHOLOGY = Path(__file__).with_name("data") / "morphology.json"
ALEF, WAW, YOD, W_CONSONANT = "ܐ", "ܘ", "ܝ", "ܭ"
TATWEEL, CODA_G = "ـ", "ܔ"
A_BAR, E_BAR, O_MARK, DOT = "\u0304", "\u0331", "\u0308", "\u0307"
WRITTEN_O = WAW + DOT
TILDE_BELOW, TILDE_ABOVE = "\u0330", "\u0303"
APICAL_MARK = "\u0324"
DEFAULT_PROFILE = "default"
SPELLING_PROFILES = {
    DEFAULT_PROFILE: dict(w_style="beth", o_tail_style="tatweel", i_tail_style="tatweel", glide_style="tatweel"),
    "compatibility": dict(w_style="waw", o_tail_style="double", i_tail_style="double", glide_style="vowel"),
}
VOWELS = frozenset("aeiouū")
SIMPLE = {"b": "ܒ", "f": "ܦ", "p": "ܦ݁", "j": "ܙ", "c": "ܫ",
          "l": "ܠ", "m": "ܡ", "n": "ܢ", "r": "ܪ", "w": W_CONSONANT,
          "y": YOD, "š": "ܫ" + TILDE_BELOW}
SERIES = {"g": ("ܓ", "ܥ"), "h": ("ܗ", "ܚ"), "k": ("ܟ", "ܩ"),
          "s": ("ܣ", "ܨ"), "t": ("ܬ", "ܛ"), "d": ("ܖ", "ܕ")}
FOREIGN = {"g'": "ܓ", "k'": "ܟ", "h'": "ܗ", "dz": "ܕ݂",
           "z": "ܕ݂", "ts": "ܬ݂", "ž": "ܙ" + TILDE_BELOW}
CHINESE = {"zhi": "ܙ̤ܝ", "chi": "ܫ̤ܝ", "shi": "ܫ̰ܝ", "ši": "ܫ̰ܝ",
           "ri": "ܙ̰ܝ", "zi": "ܕ݂ܝ", "ci": "ܬ݂ܝ", "si": "ܣ̤ܝ"}
CHINESE.update({key: CHINESE[value] for key, value in {
    "jy": "zhi", "cy": "chi", "šy": "shi", "žy": "ri", "dzy": "zi",
    "tsy": "ci", "sy": "si", "dzi": "zi", "zy": "zi"}.items()})
PARTICLES = {"i": YOD, "o": WRITTEN_O, "ni": "ܢܝ", "be": "ܒ", "de": "ܖ", "ci": "ܫܝ"}
PUNCTUATION = {",": "،", ";": "؛", "?": "؟"}
WORD_PATTERN = r"[\w\u0300-\u036f]+(?:['’ʼ][\w\u0300-\u036f]+)*(?:(?<=[gGhHkK])['’ʼ])?"
TOKEN = re.compile(WORD_PATTERN + r"|[ \u00a0]+|.", re.DOTALL)
WORD = re.compile(WORD_PATTERN + r"\Z")


def normalize(word: str) -> str:
    return (unicodedata.normalize("NFC", word).lower().replace("’", "'").replace("ʼ", "'")
            .replace("v", "ū").replace("x", "š").replace("q", "c"))


def resolve_spelling_options(profile: str = DEFAULT_PROFILE) -> dict[str, str]:
    """Return the fixed settings for one of the two Foholon spellings."""
    if profile not in SPELLING_PROFILES:
        raise ValueError(f"Unsupported spelling profile: {profile!r}; choose from {tuple(SPELLING_PROFILES)}")
    return SPELLING_PROFILES[profile].copy()


@dataclass(frozen=True)
class Unit:
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class Nucleus:
    start: int
    end: int
    core: int
    vowel: str
    glide: str = ""
    tails: str = ""


@dataclass(frozen=True)
class ParsedWord:
    source: str
    units: tuple[Unit, ...]
    nuclei: tuple[Nucleus, ...]


@dataclass(frozen=True)
class VowelPlan:
    keep_letter: bool
    mark: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class SuffixDomain:
    start: int
    end: int
    form: str
    role: str


def parse_word(word: str, *, chinese: bool = False) -> ParsedWord:
    source = normalize(word)
    if not source or any(c.isspace() for c in source):
        raise ValueError("Expected one nonempty Manchu word without field delimiters")
    units: list[Unit] = []
    position = 0
    while position < len(source):
        pair = source[position:position + 2]
        if pair in {"ng", "dz", "ts", "g'", "k'", "h'"}:
            units.append(Unit(pair, position, position + 2))
            position += 2
        elif source[position] in VOWELS | SIMPLE.keys() | SERIES.keys() | FOREIGN.keys() | {"ü"}:
            units.append(Unit(source[position], position, position + 1))
            position += 1
        else:
            raise ValueError(f"Unsupported Manchu spelling: {word!r}")
    nuclei: list[Nucleus] = []
    values = [u.text for u in units]
    i = 0
    while i < len(units):
        if values[i] not in VOWELS | {"ü"}:
            i += 1
            continue
        if nuclei and nuclei[-1].end == i:
            raise ValueError("Unsupported adjacent vowel sequence; retain an explicit boundary")
        start, glide = i, ""
        # Möllendorff ioi is the Chinese vowel ü, also in compounds.
        # Recognize it before the ordinary io glide and falling i tail.
        if values[i:i + 3] == ["i", "o", "i"]:
            nuclei.append(Nucleus(i, i + 3, i, "ü"))
            i += 3
            continue
        if i + 2 < len(units) and values[i + 2] in VOWELS and (
            values[i:i + 2] == ["i", "y"] and values[i + 2] in "aeouū"
            or values[i] in {"u", "ū"} and values[i + 1] == "w" and values[i + 2] in "aeo"
        ):
            glide = "y" if values[i] == "i" else "w"
            i += 2
        elif i + 1 < len(units) and (
            values[i] == "i" and values[i + 1] in "aeouū"
            or values[i] in {"u", "ū"} and values[i + 1] in "ae"
        ):
            glide = "y" if values[i] == "i" else "w"
            i += 1
        core, vowel = i, values[i]
        i += 1
        tails = ""
        if i < len(units) and (values[i] == "i" and vowel in VOWELS or values[i] == "o" and vowel in "aeo"):
            tails = values[i]
            i += 1
            if tails == "o" and i < len(units) and values[i] == "i":
                tails += "i"
                i += 1
        nuclei.append(Nucleus(start, i, core, vowel, glide, tails))
    if chinese and (len(nuclei) != 1 or nuclei[0].vowel != "ü"):
        raise ValueError(f"Unsupported Chinese syllable: {word!r}")
    return ParsedWord(source, tuple(units), tuple(nuclei))


@lru_cache(maxsize=1)
def morphology() -> dict:
    return json.loads(MORPHOLOGY.read_text(encoding="utf-8"))


def _domains(parsed: ParsedWord, root: str | None) -> tuple[int, tuple[SuffixDomain, ...], str]:
    source = parsed.source
    if source in morphology().get("particles", {}):
        if root is not None:
            raise ValueError(f"A recorded particle has no lexical marking root: {source!r}")
        return 0, (SuffixDomain(0, len(source), source, "particle"),), "recorded_particle"
    recipe = morphology()["words"].get(source)
    if root is not None:
        selected = normalize(root)
        if not selected or not source.startswith(selected):
            raise ValueError(f"Marking root must be a nonempty prefix of {source!r}")
        suffixes, position = [], len(selected)
        while position < len(source):
            matches = [s for s in morphology()["suffixes"] if source.startswith(s, position)]
            if not matches:
                raise ValueError(f"Unclassified material after marking root: {source[position:]!r}")
            suffix = max(matches, key=len)
            suffixes.append((position, position + len(suffix), suffix))
            position += len(suffix)
        basis = "explicit_root"
    elif recipe:
        selected, suffixes = recipe["root"], []
        if selected + "".join(recipe["suffixes"]) != source:
            raise ValueError(f"Invalid morphology recipe: {source!r}")
        position = len(selected)
        for suffix in recipe["suffixes"]:
            suffixes.append((position, position + len(suffix), suffix))
            position += len(suffix)
        basis = "recorded_analysis"
    else:
        selected, suffixes, basis = source, [], "whole_lexical_word"
        # -mbi is a grammatical headword ending; never treat an arbitrary
        # me/ken/hun-looking word as a segmented construction.
        if source.endswith("mbi") and len(source) > 3:
            selected = source[:-3]
            suffixes = [(len(selected), len(source), "mbi")]
    end = len(selected)
    if any(parsed.units[n.start].start < end < parsed.units[n.end - 1].end for n in parsed.nuclei):
        raise ValueError("Marking root splits a vowel nucleus")
    roles = recipe.get("suffix_roles") if recipe and recipe["root"] == selected else None
    if roles is not None and len(roles) != len(suffixes):
        raise ValueError(f"Suffix roles do not match recorded boundaries: {source!r}")
    domains = []
    for index, (start, stop, suffix) in enumerate(suffixes):
        role = roles[index] if roles is not None else morphology()["suffixes"][suffix]["role"]
        if role not in {"lexical", "grammatical"}:
            raise ValueError(f"Unclassified suffix role: {source!r} / {suffix!r}")
        domains.append(SuffixDomain(start, stop, suffix, role))
    return end, tuple(domains), basis


def _closed(parsed: ParsedWord, n: Nucleus) -> bool:
    units = parsed.units
    return n.end < len(units) and (n.end + 1 == len(units) or units[n.end + 1].text not in VOWELS | {"ü"})


def _series_evidence(parsed: ParsedWord, n: Nucleus) -> bool:
    # Before a rising medial the immediate i/u still chooses the onset
    # series. After a falling tail it is that tail that chooses the coda.
    if n.vowel not in "ae":
        return False
    units = parsed.units
    if not n.glide and n.start > 0 and units[n.start - 1].text in SERIES:
        return True
    if not n.tails:
        for i in range(n.end, len(units)):
            if units[i].text in VOWELS | {"ü"}:
                break
            if i + 1 < len(units) and units[i + 1].text in VOWELS | {"ü"}:
                break
            if units[i].text in SERIES:
                return True
    return False


def _plan_word(parsed: ParsedWord, root_end: int, suffixes: tuple[SuffixDomain, ...],
               full_spelling: bool) -> tuple[VowelPlan, ...]:
    units, nuclei = parsed.units, parsed.nuclei
    first_o = next((i for i, n in enumerate(nuclei) if n.vowel == "o"), None)

    def evidence_allowed(n):
        position = units[n.core].start
        if position < root_end:
            return True
        return any(s.role != "particle" and s.start <= position < s.end
                   and morphology()["suffixes"][s.form]["harmonic"]
                   for s in suffixes)

    def marking_domain(n, prior):
        position = units[n.core].start
        if position < root_end:
            return "root"
        suffix = next(s for s in suffixes if s.start <= position < s.end)
        if suffix.role in {"grammatical", "particle"}:
            return "grammatical_harmony_exempt"
        rule = morphology()["suffixes"][suffix.form]
        if n.vowel == "a" and rule.get("has_o_form") is False:
            return "no_o_form"
        if rule["harmonic"] and prior == n.vowel:
            return "inherited_harmony"
        return "independent_lexical"

    # Track the underlying vowel, even when its letter and mark are both
    # omitted. Neither neutral i/u/ū nor an isolated oo sets a new harmony.
    # The first-o spelling position above is independent of this state.
    marking_domains, prior_harmony = [], []
    harmony = None
    for n in nuclei:
        domain = marking_domain(n, harmony)
        marking_domains.append(domain)
        prior_harmony.append(harmony)
        if (domain != "grammatical_harmony_exempt" and n.vowel in "aeo"
                and not (n.vowel == "o" and n.tails.startswith("o"))):
            harmony = n.vowel

    # A series consonant can identify e anywhere in the same run, including
    # a recorded harmonic ending. It cannot identify e across an intervening
    # a/o. Fixed grammatical endings supply no evidence.
    e_proofs = {i for i, n in enumerate(nuclei) if n.vowel == "e" and evidence_allowed(n)
                and _series_evidence(parsed, n)}
    e_marks = set()
    e_proven = any(s.form == "hun" for s in suffixes)
    next_harmony = None
    clear_o_harmony = False
    for i in reversed(range(len(nuclei))):
        n = nuclei[i]
        if marking_domains[i] == "grammatical_harmony_exempt" and not evidence_allowed(n):
            continue
        if n.vowel == "o" and n.tails.startswith("o"):
            if i == first_o:
                clear_o_harmony = next_harmony == "o"
        elif n.vowel in "ao":
            next_harmony = n.vowel
            e_proven = False
        elif n.vowel == "e":
            next_harmony = "e"
            e_proven = e_proven or i in e_proofs
            if prior_harmony[i] != "e" and not e_proven:
                e_marks.add(i)
    # A distinct back-series a already makes a global e interpretation
    # impossible. Otherwise a later front e can mislead (ajige/majige).
    a_proof = any(n.vowel == "a" and _series_evidence(parsed, n) for n in nuclei)
    ambiguous_a = next((i for i, n in enumerate(nuclei) if n.vowel == "a"), None)
    if not e_proofs or a_proof or first_o is not None:
        ambiguous_a = None
    plans = []
    for i, n in enumerate(nuclei):
        initial = n.start == 0 and not n.glide
        onset = n.glide or (units[n.start - 1].text if n.start else "")
        final_retained = n.end == len(units) and not n.tails and onset in {"y", "w"}
        final_open_n = (n.end == len(units) and not n.tails and not n.glide
                        and n.start > 0 and units[n.start - 1].text == "n" and n.vowel in "aeo")
        keep = n.vowel not in "aeo" or initial or final_retained or n.vowel == "o" and i == first_o
        if full_spelling and n.vowel in "aeo":
            keep = n.vowel == "o" or initial or not _closed(parsed, n)
        reasons, mark = [], ""
        markable = marking_domains[i] in {"root", "independent_lexical"}
        if not markable:
            reasons.append(marking_domains[i])
        if initial:
            reasons.append("initial_vowel")
        if final_retained:
            reasons.append("final_retention")
        if markable and n.vowel == "e" and (full_spelling or i in e_marks):
            mark = E_BAR
            reasons.append("full_e" if full_spelling else "ambiguous_root_e")
        if markable and n.vowel == "a" and (full_spelling or i == ambiguous_a):
            mark = A_BAR
            reasons.append("full_a" if full_spelling else "a_e_ambiguity")
        if markable and n.vowel == "a" and prior_harmony[i] in {"e", "o"}:
            mark = A_BAR
            reasons.append("a_harmony_change")
        if (marking_domains[i] == "independent_lexical" and n.vowel in "ae"
                and prior_harmony[i] is not None and prior_harmony[i] != n.vowel):
            mark = A_BAR if n.vowel == "a" else E_BAR
            reasons.append("nonharmonic_lexical_vowel")
        if final_open_n:
            # This distinguishes a vowel after n from a closed final n.
            # It applies even where suffix harmony needs no disambiguation.
            mark = {"a": A_BAR, "e": E_BAR, "o": O_MARK}[n.vowel]
            reasons.append("final_open_n")
        if n.vowel == "o" and n.tails.startswith("o"):
            mark = DOT if markable and i == first_o and clear_o_harmony else ""
            reasons.append("explicit_oo")
        elif n.vowel == "o" and keep:
            # The dot is part of the vowel letter, including in grammatical
            # material when the ordinary retention rules keep its waw.
            mark = DOT
            reasons.append("first_o" if i == first_o else "written_o")
        plans.append(VowelPlan(keep, mark, tuple(reasons)))
    return tuple(plans)


def _mark(letter: str, mark: str) -> str:
    if mark in {E_BAR, APICAL_MARK}:
        letter = letter.replace(TILDE_BELOW, TILDE_ABOVE)
    return letter + mark


def _consonant(parsed: ParsedWord, index: int, *, full: bool, w_style: str) -> str:
    units, text = parsed.units, parsed.units[index].text
    if text in FOREIGN:
        return FOREIGN[text]
    if text == "ng":
        return "ܥ"
    if text == "w":
        return WAW if w_style == "waw" else W_CONSONANT
    if text in SIMPLE:
        return SIMPLE[text]
    following = units[index + 1].text if index + 1 < len(units) else None
    vowel = following if following in VOWELS | {"ü"} else next(
        (u.text for u in reversed(units[:index]) if u.text in VOWELS | {"ü"}), None)
    letter = SERIES[text][1 if vowel in {"a", "o", "ū"} else 0]
    if text == "g" and letter == "ܥ":
        if following not in VOWELS | {"ü"}:
            letter = CODA_G
        elif full:
            letter += DOT
    return letter


def _render(parsed: ParsedWord, plans: tuple[VowelPlan, ...], *, full: bool,
            mark_optional_apical: bool = False,
            w_style: str, o_tail_style: str, i_tail_style: str = "tatweel",
            glide_style: str = "tatweel", trace: list | None = None) -> str:
    output: list[str] = []
    by_start = {n.start: (n, plan) for n, plan in zip(parsed.nuclei, plans)}
    units, i = parsed.units, 0
    while i < len(units):
        if i not in by_start:
            output.append(_consonant(parsed, i, full=full, w_style=w_style))
            i += 1
            continue
        n, plan = by_start[i]
        initial = n.start == 0 and not n.glide
        if n.glide:
            output.append(YOD if n.glide == "y" else WAW if w_style == "waw" else W_CONSONANT)
        carrier = len(output) - 1
        vowel = n.vowel
        vowel_mark = plan.mark
        # Compatibility specifies the omitted vowel itself on ordinary y/w.
        # A/e before a doubled tail also omit the core vowel letter. Written
        # i/u, retained a/e/o and explicit oo require no extra mark.
        if (not initial and glide_style == "vowel" and output[carrier][0] in {YOD, WAW}
                and vowel in "aeo" and (vowel in "ae" and n.tails or
                     not plan.keep_letter and not (vowel == "o" and n.tails.startswith("o")))):
            vowel_mark = {"a": A_BAR, "e": E_BAR, "o": O_MARK}[vowel]
        if (mark_optional_apical and "grammatical_harmony_exempt" not in plan.reasons
                and vowel == "i" and not n.glide and n.start > 0
                and units[n.start - 1].text in {"z", "dz", "ts"}):
            vowel_mark = APICAL_MARK
            output[carrier] = _mark(output[carrier], APICAL_MARK)
        if trace is not None:
            reasons = list(plan.reasons)
            if vowel_mark != plan.mark:
                reasons.append("optional_apical" if vowel_mark == APICAL_MARK else "compatible_glide")
            trace.append({"source_index": units[n.core].start, "vowel": vowel,
                          "glide": n.glide, "tails": n.tails, "keep_letter": plan.keep_letter,
                          "mark": vowel_mark, "reasons": reasons})
        if vowel == "ü":
            output.append(YOD + WAW)
            output.extend(YOD if tail == "i" else WAW for tail in n.tails)
        elif vowel == "i" and n.tails.startswith("i"):
            output.append(YOD * 2 if initial or i_tail_style == "double" else TATWEEL + YOD)
            output.extend(YOD if tail == "i" else WAW for tail in n.tails[1:])
        elif vowel in "iuū":
            output.append(YOD if vowel == "i" else WAW)
        elif vowel == "o" and n.tails.startswith("o"):
            dotted_waw = WAW + vowel_mark
            output.append(dotted_waw + WAW if initial or o_tail_style == "double" else TATWEEL + dotted_waw)
            output.extend(YOD if tail == "i" else WAW for tail in n.tails[1:])
        elif n.tails and vowel in "ae":
            # Word-initial diphthongs keep their original vowel carrier.
            if initial:
                output.append(_mark(ALEF, plan.mark))
                output.append(YOD if n.tails.startswith("i") else WAW)
            else:
                if vowel_mark:
                    output[carrier] = _mark(output[carrier], vowel_mark)
                output.append((YOD * 2 if i_tail_style == "double" else TATWEEL + YOD) if n.tails.startswith("i") else
                              WAW * 2 if o_tail_style == "double" else TATWEEL + WAW)
            output.extend(YOD if tail == "i" else WAW for tail in n.tails[1:])
        else:
            if initial:
                output.append(_mark(ALEF if vowel in "ae" else WAW, plan.mark))
            elif vowel == "o" and plan.keep_letter:
                output.append(WAW + vowel_mark)
            else:
                if vowel_mark:
                    output[carrier] = _mark(output[carrier], vowel_mark)
                if plan.keep_letter:
                    output.append(ALEF)
                elif vowel == "o" and n.tails.startswith("i"):
                    output.append(YOD if i_tail_style == "double" else TATWEEL)
                elif output[carrier][0] in {YOD, WAW} and glide_style == "tatweel":
                    # Modified beth needs no placeholder.
                    output.append(TATWEEL)
            if vowel == "o" and n.tails.startswith("i"):
                output.append(YOD)
                output.extend(YOD if tail == "i" else WAW for tail in n.tails[1:])
        if n.tails and vowel in "iuū" and not (vowel == "i" and n.tails.startswith("i")):
            output.extend(YOD if tail == "i" else WAW for tail in n.tails)
        i = n.end
    return unicodedata.normalize("NFC", "".join(output))


def particle_letters(particle: str, omitted: bool, profile: str) -> str:
    """An identified particle never changes the host spelling."""
    if omitted and particle in {"i", "o"}:
        letter = YOD if particle == "i" else WAW
        style = SPELLING_PROFILES[profile][f"{particle}_tail_style"]
        return (letter if style == "double" else TATWEEL) + letter
    return PARTICLES[particle]


def explain_word(word: str, *, full_spelling: bool = False, chinese_syllable: bool = False,
                 marking_root: str | None = None, particle: str | None = None,
                 mark_optional_apical: bool = False, profile: str = DEFAULT_PROFILE) -> dict:
    """Spell one lexical word. Report host decisions separately from fused i/o."""
    options = resolve_spelling_options(profile)
    source = normalize(word)
    stem, suffix = split_particles(source, particle, morphology()["attached_particles"])
    trace = []
    if chinese_syllable and stem in CHINESE:
        if marking_root is not None:
            raise ValueError("A selected Chinese syllable cannot have a marking root")
        result = CHINESE[stem]
        if mark_optional_apical and APICAL_MARK not in result:
            result = _mark(result[:-1], APICAL_MARK) + YOD
        result = unicodedata.normalize("NFC", result)
        trace.append({"source_index": len(stem) - 1, "vowel": "apical_i", "keep_letter": True,
                      "mark": APICAL_MARK if APICAL_MARK in result else "",
                      "reasons": ["chinese_apical"]})
        end, domains, basis = len(stem), (), "chinese_syllable"
        omitted = False
    else:
        parsed = parse_word(stem, chinese=chinese_syllable)
        full = (full_spelling or chinese_syllable or any(u.text in FOREIGN for u in parsed.units)
                or any(n.vowel == "ü" for n in parsed.nuclei))
        end, domains, basis = _domains(parsed, marking_root)
        plans = _plan_word(parsed, end, domains, full)
        result = _render(parsed, plans, full=full, mark_optional_apical=mark_optional_apical,
                         trace=trace, **options)
        last = parsed.nuclei[-1] if parsed.nuclei else None
        omitted = bool(last and last.end == len(parsed.units) and last.vowel in "aeo"
                       and not last.tails and not plans[-1].keep_letter)
    attachments = []
    for letter in suffix:
        spelling = particle_letters(letter, omitted, profile)
        attachments.append({"particle": letter, "syriac": spelling, "uses_tail": omitted})
        result += spelling
        omitted = False
    info = {"source_latin": word, "normalized": source, "syriac": result,
            "spelling_profile": profile, "spelling_options": options,
            "root": stem[:end], "suffixes": [s.form for s in domains],
            "suffix_roles": [s.role for s in domains], "analysis_basis": basis,
            "vowels": trace, "attachments": attachments, "omitted_final": omitted}
    if basis == "recorded_analysis" and morphology()["words"][stem].get("status") == "tentative":
        info["warning"] = "Tentative spelling boundary. Check the source reading."
    return info


def transcribe_word(word: str, **options) -> str:
    """Transcribe one lexical word. Invalid spellings raise ValueError."""
    return explain_word(word, **options)["syriac"]
