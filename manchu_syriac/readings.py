"""Contextual readings and text conversion. A preference applies only to its input span."""
from __future__ import annotations

import json
from pathlib import Path
import re

from .spelling import (DEFAULT_PROFILE, PARTICLES, PUNCTUATION, TOKEN, WORD,
                       explain_word, normalize, particle_letters, resolve_spelling_options)


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate preference key {key!r}")
        obj[key] = value
    return obj


def load_preferences(path: str | Path) -> dict:
    """Read UTF-8 preferences. Unknown fields and duplicate keys are errors."""
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)
    _rules(data)
    return data


def _label(value):
    if (not isinstance(value, str) or not value or value.strip() != value
            or re.search(r"[^\S \u00a0]", value)):
        raise ValueError(f"Expected a nonempty, single-line term, got {value!r}")
    return value


def _fields(obj, allowed):
    if not isinstance(obj, dict) or obj.keys() - set(allowed):
        raise ValueError(f"Expected an object with fields from {sorted(allowed)}, got {obj!r}")


def _rule(term, spec, default):
    _label(term)
    _fields(spec, ["mode", "reading", "syriac", "omitted_final", "chinese_syllable", "parts"])
    mode = spec.get("mode", default)
    if mode == "preserve":
        _fields(spec, ["mode"])
    elif mode == "custom":
        _fields(spec, ["mode", "syriac", "omitted_final"])
        value = _label(spec.get("syriac"))
        if not re.search(r"[\u0710-\u072f\u074d-\u074f]", value) or not re.fullmatch(
                r"[\u0700-\u070d\u0710-\u074f\u0300-\u036f\u0640 ]+", value):
            raise ValueError(f"Expected a Syriac spelling for {term!r}")
        if not isinstance(spec.get("omitted_final", False), bool):
            raise ValueError("omitted_final must be a boolean")
    elif mode in ("naturalized", "phonetic", "full"):
        _fields(spec, ["mode", "reading", "chinese_syllable", "parts"])
        if mode == "phonetic" and "reading" not in spec:
            raise ValueError(f"Phonetic mode requires a reading for {term!r}")
        reading = _label(spec.get("reading", term))
        if not isinstance(spec.get("chinese_syllable", False), bool):
            raise ValueError("chinese_syllable must be a boolean")
        if "parts" in spec:
            parts = spec["parts"]
            if not isinstance(parts, list) or not parts or "chinese_syllable" in spec:
                raise ValueError("Supply a list of word parts with their own syllable flags")
            for part in parts:
                _fields(part, ["latin", "chinese_syllable"])
                _label(part.get("latin"))
                if not isinstance(part.get("chinese_syllable", False), bool):
                    raise ValueError("chinese_syllable must be a boolean")
            if "".join(p["latin"] for p in parts) != reading:
                raise ValueError(f"Parts must reconstruct {reading!r}")
    else:
        raise ValueError(f"Unknown reading mode {mode!r}")
    return {**spec, "mode": mode}


def _rules(preferences):
    _fields(preferences, ["foreign_default", "foreign_words", "occurrences"])
    default = preferences.get("foreign_default", "full")
    if default not in ("naturalized", "full", "preserve", "phonetic", "custom"):
        raise ValueError(f"Unknown foreign_default {default!r}")
    terms, occurrences = preferences.get("foreign_words", {}), preferences.get("occurrences", [])
    if not isinstance(terms, dict) or not isinstance(occurrences, list):
        raise ValueError("foreign_words must be an object and occurrences a list")
    rules = {term: {0: _rule(term, spec, default)} for term, spec in terms.items()}
    for entry in occurrences:
        if not isinstance(entry, dict):
            raise ValueError("Each occurrence must be an object")
        spec = entry.copy()
        term = _label(spec.pop("term", None))
        index = spec.pop("occurrence", None)
        bucket = rules.setdefault(term, {})
        if type(index) is not int or index < 1 or index in bucket:
            raise ValueError(f"Invalid or duplicate occurrence {index!r} for {term!r}")
        bucket[index] = _rule(term, spec, default)
    return rules


def _spans(text, rules):
    """Find literal terms at word boundaries. Prefer the longest match at a start."""
    spans = {}
    if not rules:
        return spans
    boundaries = {match.start() for match in TOKEN.finditer(text)}
    boundaries.add(len(text))
    for term, choices in rules.items():
        number = 0
        for hit in re.finditer(re.escape(term), text):
            if hit.start() not in boundaries or hit.end() not in boundaries:
                continue
            number += 1
            rule = choices.get(number, choices.get(0))
            if rule and (hit.start() not in spans or hit.end() > spans[hit.start()][0]):
                spans[hit.start()] = (hit.end(), rule)
    return spans


def _foreign(term, rule, profile, optional):
    mode = rule["mode"]
    if mode == "preserve":
        return {"mode": mode, "syriac": term}
    if mode == "custom":
        return {"mode": mode, "syriac": rule["syriac"], "omitted_final": rule.get("omitted_final", False)}
    reading = rule.get("reading", term)
    parts = rule.get("parts") or [
        {"latin": word, "chinese_syllable": rule.get("chinese_syllable", False)}
        for word in reading.split()
    ]
    analyses = [explain_word(part["latin"], full_spelling=mode != "naturalized",
                             chinese_syllable=part.get("chinese_syllable", False),
                             mark_optional_apical=optional, profile=profile) for part in parts]
    gaps = [] if "parts" in rule else re.findall(r"[ \u00a0]+", reading)
    rendered = "".join((gaps[i - 1] if gaps and i else "") + a["syriac"]
                       for i, a in enumerate(analyses))
    return {"mode": mode, "reading": reading, "parts": analyses,
            "syriac": rendered,
            "omitted_final": analyses[-1]["omitted_final"]}


def explain_text(text: str, preserve_terms=None, *, preferences=None, full_spelling=False,
                 full_spelling_terms=None, chinese_syllables=None, marking_roots=None,
                 attached_particles=None, mark_optional_apical=False,
                 profile=DEFAULT_PROFILE, strict=False) -> dict:
    """Return converted text, decisions at original input offsets and any unconverted tokens."""
    resolve_spelling_options(profile)
    rules = _rules({} if preferences is None else preferences)
    for term in preserve_terms or ():
        rules[_label(term)] = {0: {"mode": "preserve"}}
    spans = _spans(text, rules)
    full = _spans(text, {_label(t): {0: True} for t in full_spelling_terms or ()})
    chinese = set(chinese_syllables or ())
    roots, particles = marking_roots or {}, attached_particles or {}
    selected = chinese | roots.keys() | particles.keys()

    def lexical(token, use_full):
        return explain_word(token, full_spelling=use_full, chinese_syllable=token in chinese,
                            marking_root=roots.get(token), particle=particles.get(token),
                            mark_optional_apical=mark_optional_apical, profile=profile)

    for term in selected:
        lexical(term, full_spelling)
    output, decisions, warnings = [], [], []
    position = 0
    full_until = 0
    host = None
    while position < len(text):
        start = position
        if start in full:
            full_until = max(full_until, full[start][0])
        if start in spans:
            position, rule = spans[start]
            token = text[start:position]
            info = _foreign(token, rule, profile, mark_optional_apical)
        else:
            match = TOKEN.match(text, start)
            token, position = match.group(), match.end()
            if not WORD.fullmatch(token):
                output.append(PUNCTUATION.get(token, token))
                if not re.fullmatch(r"[ \u00a0]+", token):
                    host = None
                continue
            source = normalize(token)
            named = position <= full_until
            directed = named or token in selected
            protected = any(c.isdigit() for c in token) or (not directed and (
                len(token) > 1 and token.isupper() or any(c.isupper() for c in token[1:])))
            if protected:
                info = {"mode": "protected", "syriac": token}
            elif not directed and source in PARTICLES:
                joined = host is not None and bool(output) and bool(re.fullmatch(r"[ \u00a0]+", output[-1]))
                tail = joined and host["omitted_final"] and source in ("i", "o")
                if joined:
                    output.pop()
                info = {"mode": "particle", "joined": joined, "uses_tail": tail,
                        "syriac": particle_letters(source, tail, profile),
                        "omitted_final": source in ("be", "de")}
            else:
                try:
                    info = {"mode": "lexical", **lexical(token, full_spelling or named)}
                except ValueError as exc:
                    if strict or directed:
                        raise ValueError(f"At character {start}, {token!r}: {exc}") from exc
                    info = {"mode": "unconverted", "syriac": token, "warning": str(exc)}
        info.update(start=start, end=position, input=token)
        for analysis in info.get("parts", [info]):
            if "warning" in analysis:
                warnings.append({"start": start, "input": token, "message": analysis["warning"]})
        decisions.append(info)
        output.append(info["syriac"])
        host = info if "omitted_final" in info else None
    return {"input": text, "profile": profile, "syriac": "".join(output),
            "tokens": decisions, "warnings": warnings}


def transcribe_text(text: str, preserve_terms=None, **options) -> str:
    """Convert a passage with contextual reading and particle handling."""
    return explain_text(text, preserve_terms, **options)["syriac"]


def transcribe(headword: str, **options) -> str:
    """Convert a single strict headword field, which may contain several words."""
    if not headword.strip() or re.search(r"[\r\n\t]", headword):
        raise ValueError("Expected one nonempty headword field without tabs or newlines")
    return transcribe_text(headword, strict=True, **options)
