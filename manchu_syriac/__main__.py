"""Command line interface for the Foholon reference implementation."""
import argparse
import json
from pathlib import Path
import sys

from . import __version__, explain_text, explain_word, load_preferences
from .spelling import SPELLING_PROFILES


def main(argv=None):
    parser = argparse.ArgumentParser(description="Transcribe Möllendorff Latin into Foholon Syriac.")
    parser.add_argument("--version", action="version", version=__version__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("text", nargs="?", help="input text (otherwise UTF-8 stdin)")
    inputs.add_argument("--input", type=Path, help="UTF-8 input file")
    parser.add_argument("--output", type=Path, help="write UTF-8 to this file")
    parser.add_argument("--profile", choices=tuple(SPELLING_PROFILES), default="default")
    parser.add_argument("--explain", action="store_true", help="emit a JSON report with spelling decisions")
    parser.add_argument("--strict", action="store_true", help="reject unsupported tokens in running text")
    parser.add_argument("--full-spelling", action="store_true", help="use explicit Foholon vowel spelling")
    parser.add_argument("--mark-optional-apical", action="store_true", help="include optional Chinese apical marks")
    parser.add_argument("--chinese-syllable", action="append", default=[], metavar="TERM")
    parser.add_argument("--preserve", action="append", default=[], metavar="TERM")
    parser.add_argument("--full-spelling-term", action="append", default=[], metavar="TERM")
    parser.add_argument("--preferences", type=Path, help="JSON foreign-word preferences")
    parser.add_argument("--foreign", action="append", default=[], metavar="TERM", help="declare a foreign term")
    parser.add_argument("--foreign-default", choices=("full", "naturalized", "preserve"))
    parser.add_argument("--word", action="store_true", help="one lexical word, bypass text-level particle handling")
    parser.add_argument("--root", help="explicit marking root for --word")
    parser.add_argument("--particle", choices=("i", "o"), help="identify a fused particle for --word")
    args = parser.parse_args(argv)
    if not args.word and (args.root or args.particle):
        parser.error("--root and --particle require --word")
    if args.word and (args.preferences or args.preserve or args.full_spelling_term
                      or args.foreign or args.foreign_default):
        parser.error("term and preference options require text mode")
    try:
        if args.input and args.output and (args.input.resolve() == args.output.resolve()
                                           or args.output.exists() and args.input.samefile(args.output)):
            parser.error("choose an output path different from the source")
        raw = args.text
        if raw is None:
            raw = (args.input.read_bytes() if args.input else sys.stdin.buffer.read()).decode("utf-8-sig")
        common = dict(profile=args.profile, full_spelling=args.full_spelling,
                      mark_optional_apical=args.mark_optional_apical)
        if args.word:
            word = raw.rstrip("\r\n")
            if args.chinese_syllable and args.chinese_syllable != [word]:
                parser.error("--chinese-syllable must match the single word")
            report = explain_word(word, marking_root=args.root, particle=args.particle,
                                  chinese_syllable=bool(args.chinese_syllable), **common)
        else:
            prefs = load_preferences(args.preferences) if args.preferences else {}
            if args.foreign_default:
                prefs["foreign_default"] = args.foreign_default
            for term in args.foreign:
                prefs.setdefault("foreign_words", {}).setdefault(term, {})
            report = explain_text(raw, preferences=prefs, preserve_terms=args.preserve,
                                  full_spelling_terms=args.full_spelling_term,
                                  chinese_syllables=args.chinese_syllable, strict=args.strict, **common)
        if args.explain:
            result = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        else:
            result = report["syriac"]
            for warning in report.get("warnings", []):
                print(f"{warning['input']!r} at {warning['start']}: {warning['message']}", file=sys.stderr)
            if report.get("warning"):
                print(report["warning"], file=sys.stderr)
        if args.output:
            args.output.write_bytes(result.encode("utf-8"))
        else:
            if args.text is not None and not result.endswith("\n"):
                result += "\n"
            sys.stdout.buffer.write(result.encode("utf-8"))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
