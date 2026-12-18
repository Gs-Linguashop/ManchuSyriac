# Reproduce the Qingwen Qimeng preface

The [Latin title and passage](preface.latin.txt) reproduce the Möllendorff section of the [Chinese README](../README.md), including its closing attribution. The [default](preface.default.txt) and [compatibility](preface.compatibility.txt) files give parallel spellings. The default also appears in the README. This is one worked example. The source passage retains its own rights status.

The [reading selections](preface.json) apply full Foholon spelling to selected forms in this passage. They keep `Cheng` in the Latin text and use `Ceng` for conversion. `Sioi` uses automatic ü. The settings for `siyan šeng` here reproduce the reference passage. The [preferences example](preferences.json) illustrates a writer choosing to naturalize the same expression.

Run from the repository root. The following commands write separate review files.

```sh
python -m manchu_syriac --strict --preferences examples/preface.json --input examples/preface.latin.txt --output review.default.txt
python -m manchu_syriac --strict --profile compatibility --preferences examples/preface.json --input examples/preface.latin.txt --output review.compatibility.txt
python -m unittest tests.test_cases.ReferenceTests.test_preface
```

The test converts the source in memory and compares both committed examples, the Latin source and the README's default passage. Review any discrepancy before replacing an example. Check the title, both paragraphs, punctuation, names, joined particles and direction of marks.
