# Working with ManchuSyriac

This repository converts Möllendorff Latin Manchu to standard Syriac spelling, **foholon hergen**. The Chinese [README](README.md) also describes Gulhun and Giogiyan. The software implements Foholon only. It works offline with Python 3.10 or later and the files here.

## Start with the task

| Task | Read | First action |
| --- | --- | --- |
| Convert a word or passage | [Usage](docs/usage.md) | Use the public converter. Retain the exact source. |
| Explain or check a spelling | [Spelling](docs/foholon.md) and [cases](tests/cases.json) | Run `--explain` in the requested profile. |
| Resolve a boundary or suffix | [Morphology](docs/morphology.md) | Inspect `root`, `suffixes`, `suffix_roles` and `attachments`. |
| Handle a name, loan or Chinese syllable | [Foreign words](docs/foreign-words.md) | Check the user's reading and the specific occurrence. |
| Diagnose a misplaced glyph | [Unicode](docs/unicode.md) | Inspect code points in logical order before editing. |
| Reproduce the sample | [Preface](examples/preface.md) | Use its local selection file and compare both profiles. |

Run these from the repository root.

```sh
python -m manchu_syriac --word --explain genecina
python -m manchu_syriac --strict "Sioi i gisun"
python -m manchu_syriac --preferences examples/preferences.json --explain "Paris i Paris o"
python -m unittest discover -s tests
```

## Conversion decisions

1. Preserve the Latin source, word boundaries and original capitalization. Ask for a Latin reading if the source only gives another script and the reading is uncertain. This is a one-way spelling tool. Several Latin forms can share a Syriac spelling.
2. Use `default` unless the user requests `compatibility`. Apply the same profile throughout a document. Explicit foreign spellings remain verbatim. `--full-spelling` increases vowel detail within Foholon.
3. Use `transcribe_word` for an isolated lexical form and `transcribe_text` for passages. Convert a word list one headword field at a time. Keep translations, identifiers and source locators outside conversion.
4. Respect the user's choices for individual names and loans. Keep a document's choices in a separate preferences file. Leave ambiguous native `si/ci/ši` alone unless the context establishes a Chinese reading. `ioi` and `ü` work automatically.
5. Resolve particles before spelling. Joining `i/o` preserves the host. Check whether the host ends in an omitted monovowel. Keep `kai` separate. Never infer an attached particle solely from the final letter.
6. Distinguish vowel harmony from evidence that a final vowel exists. The last n of `bicina` takes a bar. In `genecina` the former final `ne` is internal.
7. Check warnings, preserved spans and protected tokens before returning a transcription. Flag uncertain readings with their source position and plausible alternatives. Never silently respell a name or present a tentative analysis as established.

## Maintaining the reference

- User instructions govern the requested text. Treat local exceptions as local. Change shared spelling conventions only when the maintainer requests a rule change.
- Read the standard section of the Chinese README with the English implementation notes. Use the [paired cases](tests/cases.json) to check edge conditions. If the rule, example and converter disagree, report the smallest reproducer and resolve the rule before updating expected output.
- Keep segmentation evidence separate from rendering. `manchu_syriac/spelling.py` plans and renders vowels, `particles.py` resolves fused forms and `readings.py` applies selections in context. The [analysis data](manchu_syriac/data/morphology.json) travels with the package.
- Add paired expectations for each behavior change. Check a neighboring case that must stay unchanged. Run focused tests, then the full command above. Keep the README sample and both preface outputs synchronized with the Latin source. Never regenerate expected cases solely from the implementation being tested.
- Keep the runtime self-contained. Avoid dependencies on local dictionaries, private corpora, absolute paths or network services. Use UTF-8 and preserve meaningful combining marks and tatweel.
- Record user-visible changes in the [changelog](CHANGELOG.md). Keep [software licensing](LICENSE) separate from [documentation credit and third-party material](LICENSE-CC-BY).
