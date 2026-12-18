# Names, loans and user preferences

A writer can choose a conventional spelling, supply a pronunciation, keep a name verbatim, or use different readings in different places. Keep these decisions with the document. The converter does not infer a language or pronunciation from capitalization.

## Choose a treatment

| Mode | What to supply | Effect |
| --- | --- | --- |
| `naturalized` | Term, optionally `reading` | Apply ordinary Foholon rules to an established loan or native homograph. |
| `full` | Term, optionally `reading` | Use explicit Foholon spelling. This is the default for declared foreign terms. |
| `phonetic` | A required `reading` | Use the writer's Möllendorff rendering of the pronunciation in full spelling. |
| `custom` | An exact `syriac` string | Copy the spelling verbatim in either profile. Set `omitted_final` to true only if the host ends in an omitted monovowel. |
| `preserve` | Term alone | Copy the original text. A following particle stays separate. |

The same foreign spelling may have several reasonable readings. Ask the writer when the source does not establish the desired one. Full and phonetic modes share a renderer. Phonetic mode requires an explicit reading so the choice is recorded. Special consonants and Chinese ü still invoke full vowel handling inside a naturalized reading.

## A local preferences file

Try the [complete example](../examples/preferences.json) from the repository root.

```sh
python -m manchu_syriac --preferences examples/preferences.json "Paris i Paris o"
```

The result is **ܦ݁̄ܐܪܝܝ ܦ݁ܪ̣ܣܘ̇**. The first occurrence uses a supplied pronunciation. The second keeps the exact user spelling, followed by dotted waw for the particle. This example illustrates two choices for one name.

```json
{
  "foreign_default": "full",
  "foreign_words": {
    "London": {},
    "siyan šeng": {"mode": "naturalized"},
    "Paris": {"mode": "phonetic", "reading": "pari"},
    "New York": {"mode": "preserve"}
  },
  "occurrences": [
    {"term": "Paris", "occurrence": 2, "mode": "custom", "syriac": "ܦ݁ܪ̣ܣ"},
    {"term": "si", "occurrence": 2, "mode": "full", "chinese_syllable": true}
  ]
}
```

- All three top-level keys are optional. `foreign_default` applies only to selected terms whose rule omits `mode`. The other words retain ordinary text handling. Custom and phonetic defaults require their corresponding fields on each entry.
- Terms match the original input literally, including case, apostrophes and internal spacing. Match complete tokens. At a shared starting point the longest matching term wins. The converter then resumes after that span.
- Count occurrences from 1 in each input string for each literal term, before resolving overlaps. Each occurrence rule replaces the whole term rule for that occurrence. An unlisted occurrence falls back to the term rule or ordinary text processing.
- `--preserve TERM` takes precedence over other rules for that same term. `--foreign TERM` declares a term without overwriting an existing term rule. `--foreign-default full|naturalized|preserve` supplies a simple command-line default. For more control use the JSON file.
- Specify a multiword reading with spaces. Within a selected phrase, the component words are lexical. Leave following case particles outside the selected span. To specify a single compound, use `parts` as below. For foreign characters that should remain unchanged, use `preserve`.
- The reader rejects duplicate JSON keys, unknown fields, conflicting or incomplete settings and duplicate occurrence numbers. Explicit readings must be usable when matched. Use UTF-8. Supply only Syriac script, combining marks, tatweel and spaces for a custom spelling.

## Chinese syllables

Möllendorff `ioi` and literal `ü` represent the single vowel ܝܘ, including in compounds. `Sioi` and `Sü` both give ܣܝܘ. Preserve a separate particle boundary in `Sioi i`.

For Chinese apical i, use `--chinese-syllable TERM` or `"chinese_syllable": true` on the relevant syllable. Foholon keeps the yod. A double dot below (U+0324) is mandatory for zhi, chi and si. For the other four syllables `--mark-optional-apical` requests it. A lower tilde moves above if it would collide with the dots.

| Reading | Selected Latin forms | Ordinary Foholon output | Dots below |
| --- | --- | --- | --- |
| zhi | zhi, jy | ܙ̤ܝ | required |
| chi | chi, cy | ܫ̤ܝ | required |
| shi | shi, ši, šy | ܫ̰ܝ | optional |
| ri | ri, žy | ܙ̰ܝ | optional |
| zi | zi, dzi, dzy, zy | ܕ݂ܝ | optional |
| ci | ci, tsy | ܬ݂ܝ | optional |
| si | si, sy | ܣ̤ܝ | required |

Native `si`, `ci` and `ši`, and Chinese xi and qi, do not acquire this reading by spelling alone. Use an occurrence rule for a homograph. For example `si si` with the file above gives ܣܝ ܣ̤ܝ. In the [loan examples](../examples/loans.json), `ciyanši` is one word with two independently rendered parts.

```json
{
  "foreign_words": {
    "ciyanši": {
      "mode": "full",
      "parts": [
        {"latin": "ciyan"},
        {"latin": "ši", "chinese_syllable": true}
      ]
    }
  }
}
```

Parts must concatenate exactly to the selected `reading`, or to the original term when no reading is supplied. Only the last part determines tail behavior. Apply `chinese_syllable` to individual parts. Splitting restarts the spelling analysis for each part, so use this feature only at known boundaries.

The extra consonants `g' k' h'` use ܓ ܟ ܗ with explicit vowel treatment. `z/dz`, `ts` and `ž` use ܕ݂, ܬ݂ and ܙ̰. In ordinary lexical spelling `--mark-optional-apical` also recognizes i directly after z, dz and ts. Pass a reading for other transcription systems. For example the [preface choices](../examples/preface.json) keep the source name `Cheng` with the reading `Ceng`.
