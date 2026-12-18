# Word boundaries and spelling evidence

Foholon uses morphological information to decide which vowels can be inferred. The [bundled analyses](../manchu_syriac/data/morphology.json) cover specific spellings. They provide a limited aid to conversion. They cannot identify every lemma, sense or grammatical function in a new text.

## Establish the host

In running text, `i ni be de ci` and interrogative `o` attach to a preceding converted host across ordinary spaces or nonbreaking spaces. Their usual letters are ܝ, ܢܝ, ܒ, ܖ, ܫܝ and ܘ̇ respectively. Punctuation, tabs, line breaks, protected or preserved text and conversion failures break the connection. `kai` remains a separate word. Use `--word` for an isolated lexical reading or a local `naturalized` selection for a homograph in context.

First render the entire host. Its harmony, consonant series, final vowel marking and retained letters stay intact. For an i/o particle check `omitted_final` on the host.

| Host and particle | Default | Compatibility | Reason |
| --- | --- | --- | --- |
| `abka i` | ܐܒܩـܝ | ܐܒܩܝܝ | The final a is omitted. |
| `biya i` | ܒܝܐܝ | ܒܝܐܝ | The final aleph is present. |
| `seme o` or `semeo` | ܣܡـܘ | ܣܡܘܘ | The final e is omitted. The o tail is undotted. |
| `urse i` or `ursei` | ܘܪܣـܝ | ܘܪܣܝܝ | The final e is omitted. |
| `bi o` or `bio` | ܒܝܘ̇ | ܒܝܘ̇ | The host ends in written i. |
| `arambi o` or `arambio` | ܐܪܡܒܝܘ̇ | ܐܪܡܒܝܘ̇ | The host ends in written i. |

An omitted final monovowel takes the profile's special i/o tail. A consonant, written vowel or diphthong takes ordinary ܝ or ܘ̇. A bar can signal an omitted vowel. The last character of a rendered string is insufficient evidence.

Only the four fused forms above split automatically. With a known boundary specify `--word --particle o` on the fused input, or pass `attached_particles={"semeo": "o"}` to the text API. A lexical `oi` or `oo` remains a diphthong unless a boundary is established independently.

## Evaluate the marking domain

1. Resolve recorded standalone particles `tome` and `ume`. For other words prefer an explicit marking root, then an exact recorded analysis. The supplied root must be a prefix. The converter matches the longest registered suffix at each step and rejects unclassified remainders or a split through a vowel nucleus.
2. Without a record, treat a word as lexical material, with a limited exception for a final `-mbi` following a nonempty stem. Avoid mechanically stripping endings such as `-me`, `-ken` and `-hun`. A matching string alone is weak evidence.
3. Check the suffix's **role** separately from whether it is **harmonic**. A grammatical suffix does not need a harmony mark. A harmonic suffix can supply consonant evidence for an earlier e. A fixed grammatical ending supplies no such evidence. Lexical suffixes can require a mark if their vowel cannot be inferred.
4. Check final n on the entire host after suffixation. This indicates whether a vowel follows the consonant. It applies independently of the harmony decision.

For example, `gene` ܓܢ̱ has a final ne. In `genecina` ܓܢܫܝܢ̄ that ne is internal. The front g establishes e. The suffix `-cina` still ends in an open na, also visible in `bicina` ܒܝܫܝܢ̄. Check the last vowel in `python -m manchu_syriac --word --explain genecina`.

An identified `-hun` can signal e harmony. The written consonants of `-giyen` do not establish the same contrast. The related `-giyan` has no o form, so its a needs no extra disambiguation. See `no_o_form`, `inherited_harmony` and `independent_lexical` in the [planner](../manchu_syriac/spelling.py).

## Audit or extend the data

The JSON records suffix properties, particle forms, fused spellings and exact word analyses. Each analysis must reconstruct the normalized spelling from `root` plus `suffixes`. A local `suffix_roles` array overrides the default roles in order. Example identifiers point to the preface here (`preface`), study units from *Huabi* (`huabi-…`) or the Manchu Old Archives (`dangse-…`). Those labels are provenance hints. Conversion needs no external source files.

The boundaries of `meterakū` and `umaiserakū` are tentative. Review the warning before relying on them. For new ambiguities, keep a local reading with its source locator until the segmentation is supported. For a shared change, record the evidence and add both positive and neighboring negative cases to [the tests](../tests/cases.json).
