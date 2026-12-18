# Unicode and direction

Use UTF-8 in logical reading order. Keep a Latin source alongside the Syriac. The renderer normalizes generated words to NFC. Exact custom spellings and preserved input retain the characters supplied by the writer.

| Character | Code point | Function |
| --- | --- | --- |
| ܐ | U+0710 | Aleph for a/e |
| ܘ | U+0718 | Waw for u/ū, written o with a dot, o tail, compatible w |
| ܝ | U+071D | Yod for i, y or an i tail |
| ܭ | U+072D | Persian Bheth for default consonantal or medial w |
| ܔ | U+0714 | Back-series g in a coda |
| ـ | U+0640 | Tatweel in the default spelling |
| ܢ̄ | U+0304 | Macron above for a |
| ܢ̱ | U+0331 | Macron below for e |
| ܘ̇ | U+0307 | Dot above for written o |
| ܢ̈ | U+0308 | Two dots above for omitted o |
| ܣ̤ | U+0324 | Two dots below for Chinese apical i |
| ܫ̰ / ܫ̃ | U+0330 / U+0303 | Tilde below or above |
| ܦ݁ / ܬ݂ | U+0741 / U+0742 | Qushshaya and Rukkakha consonant marks |

The examples in combining-mark rows include a carrier letter. A visually similar mark may encode a different character. NFC can reorder multiple combining marks on one letter. In `šeng` ܫ̱̃ܥ a lower bar accompanies the upper tilde.

## Check the text before changing it

```python
import unicodedata as ud
from manchu_syriac import transcribe_word

word = transcribe_word("doobonggo")
for ch in word:
    print(f"U+{ord(ch):04X}", ud.name(ch, "unknown"))
```

Compare code points in source order. Do not reverse strings, strip combining characters or replace tatweel with whitespace. In HTML, isolate Syriac spans with `<bdi dir="rtl">…</bdi>` and keep Latin annotations outside. Use a font that supports Syriac shaping and combining marks. Check a sample containing ܭ, ܖ, ܫ̱̃ and ـܘ̇ in the actual reading application.

If tatweel or Persian Bheth renders poorly, convert the same Latin source again with `--profile compatibility`. A global character substitution cannot recover the vowels needed on compatible y and w. Keep display controls outside stored spelling data.
