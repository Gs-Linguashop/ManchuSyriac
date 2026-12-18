# Foholon quick start

Use Python 3.10 or later from the repository root. Conversion and tests use only the standard library. No installation, model, network connection, dictionary or separate data download is required.

```sh
python -m manchu_syriac "Sioi i gisun"
```

The result is **ܣܝܘܝ ܓܝܣܘܢ**. The first word contains Chinese ü. The following genitive `i` joins it. For an extended example, reproduce the [preface](../examples/preface.md).

## Select the unit of work

| Input | Command | Result |
| --- | --- | --- |
| A lexical word | `python -m manchu_syriac --word be` | ܒ̱ |
| Running text | `python -m manchu_syriac "bi be"` | ܒܝܒ |
| A fused particle | `python -m manchu_syriac --word --particle o semeo` | ܣܡـܘ |
| A name in full spelling | `python -m manchu_syriac --foreign London London` | ܠܘ̇ܢܕܘ̇ܢ |
| A selected Chinese syllable | `python -m manchu_syriac --chinese-syllable si si` | ܣ̤ܝ |
| A compatibility form | `python -m manchu_syriac --profile compatibility booi` | ܒܘܘܝ |

Pass a quoted argument, `--input PATH`, or UTF-8 standard input. Use `--output PATH` for a separate UTF-8 result. An initial UTF-8 BOM is accepted on files and input streams. Text mode preserves line endings and tabs. The CLI adds a final newline for a positional argument printed to the terminal. It refuses to write to the input path.

```sh
python -m manchu_syriac --strict --preferences examples/preface.json --input examples/preface.latin.txt --output result.txt
python -m manchu_syriac --word --root gene --explain genecina
python -m manchu_syriac --preferences examples/preferences.json --explain "Paris i Paris o"
```

- `--word` requires one lexical spelling. It accepts `--root` for a known marking boundary and `--particle i` or `--particle o` for an ending already present. In text mode the converter handles separate particles and known fused forms.
- `--full-spelling` gives more explicit Foholon vowels. `--full-spelling-term TERM` restricts that choice to matching text. Both [profiles](foholon.md) allow full spelling.
- `--foreign TERM`, `--foreign-default`, `--preserve TERM` and `--preferences FILE` control [local choices](foreign-words.md). Repeat term flags for multiple selections. `--mark-optional-apical` adds the optional Chinese double dots where supported.
- `--strict` stops on unsupported words. Otherwise the CLI keeps the original token and reports the problem on standard error. `--explain` places warnings in the JSON. Invalid options, input or preferences cause exit code 2.
- `--help` lists all options. For an installed command, `python -m pip install .` builds the package using setuptools and adds `manchu-syriac`. Running directly from the checkout avoids the build step.

## Python interface

```python
from manchu_syriac import (
    explain_text, explain_word, load_preferences,
    transcribe, transcribe_text, transcribe_word,
)

assert transcribe_word("bicina") == "ܒܝܫܝܢ̄"
assert transcribe("Sioi i") == "ܣܝܘܝ"
assert transcribe_text("seme o", profile="compatibility") == "ܣܡܘܘ"

prefs = load_preferences("examples/preferences.json")
report = explain_text("Paris i Paris o", preferences=prefs, strict=True)
print(report["syriac"], report["warnings"])
word = explain_word("genecina", marking_root="gene")
print(word["root"], word["suffixes"], word["vowels"][-1]["reasons"])
```

`transcribe_word` and `explain_word` accept `profile`, `full_spelling`, `mark_optional_apical`, `chinese_syllable`, `marking_root` and `particle`. An invalid word raises `ValueError`.

`transcribe_text` and `explain_text` accept `profile`, `full_spelling`, `mark_optional_apical`, `preferences`, `strict`, collections `preserve_terms`, `full_spelling_terms`, `chinese_syllables` and exact token maps `marking_roots` and `attached_particles`. Supply collections as lists or sets, even for one term. Use `explain_text` to audit warnings. `transcribe` is strict text conversion for a single nonempty headword field. It rejects tabs and line breaks.

For a TSV, parse the rows first and convert each headword separately. Store its source spelling alongside the result. Keep identifiers and glosses outside the conversion call. Distinct words may have identical output.

## Reading a report

A text report includes `input`, `profile`, `syriac`, `tokens` and `warnings`. Token `start` and `end` are zero-based Python character offsets into the original string, with the end excluded. Punctuation and separators are reflected in the output. Use `input[start:end]` to recover the selected span. A particle records `joined` and `uses_tail`. A selected reading may have a list of `parts` with their own word reports.

A word report gives `source_latin`, `normalized`, `spelling_profile`, `spelling_options`, `syriac`, `analysis_basis`, `root`, `suffixes`, `suffix_roles`, `vowels`, `attachments` and `omitted_final`. A tentative analysis adds `warning`. Vowel `source_index` refers to the normalized word. `keep_letter` is the planning decision for the core vowel. The renderer can combine it with a tail. `mark` records the selected combining character. Several reasons can apply at once.

For `genecina`, the last vowel has both `grammatical_harmony_exempt` and `final_open_n`. [Morphology](morphology.md) explains why both apply. For `deyen`, `compatible_glide` explains a mark required by the compatibility profile.

Strict mode checks spelling syntax. It cannot verify a language, translation, name reading or suffix analysis. Digit-bearing tokens, longer all-capital strings and internal capitals are normally protected. Check `protected`, `preserve` and `unconverted` spans when complete coverage matters.
