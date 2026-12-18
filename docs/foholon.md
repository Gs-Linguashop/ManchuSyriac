# Standard spelling • foholon hergen

This is the English implementation guide to the standard section of the [Chinese reference](../README.md). The [paired cases](../tests/cases.json) give exact expected strings. Examples illustrate spelling decisions and do not establish historical attestations.

## 1. Identify the reading

Start from Möllendorff Latin. Preserve the original and normalize a working copy to NFC and lowercase. The input aliases `v`, `x` and `q` stand for `ū`, `š` and `c`. In text mode mark proper names, loans and ambiguous [Chinese syllables](foreign-words.md) explicitly. Identify [attached particles and known suffixes](morphology.md) before deciding which vowels need marks.

Read `ng`, `dz`, `ts`, `g'`, `k'` and `h'` as single units. Read `ioi` and `ü` as the one Chinese vowel ܝܘ, even within a compound. Identify a rising medial, the core vowel and any falling tail. In `niowanggiyan` the first core is o. In `booi` a single o core has an o tail and then an i tail. In `Sioi i` the final i belongs to the particle.

## 2. Choose consonants

| Latin | g | h | k | s | t | d |
| --- | --- | --- | --- | --- | --- | --- |
| Before e, i, u, ü | ܓ | ܗ | ܟ | ܣ | ܬ | ܖ |
| Before a, o, ū | ܥ | ܚ | ܩ | ܨ | ܛ | ܕ |

An onset uses the immediately following vowel, including the i or u of a rising medial. A coda uses the preceding vowel, including a falling tail. Back-series g in a coda uses ܔ. In full spelling a back-series g onset uses ܥ̇. The digraph ng uses ܥ.

| Latin | b | f | p | j | c | l | m | n | r | w | y | š |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Default | ܒ | ܦ | ܦ݁ | ܙ | ܫ | ܠ | ܡ | ܢ | ܪ | ܭ | ܝ | ܫ̰ |

The tilde can move above to leave room for a lower vowel mark. See [Unicode](unicode.md) for exact characters and [foreign words](foreign-words.md) for additional letters.

## 3. Decide which vowel letters survive

- Write i as ܝ and u/ū as ܘ. The consonant series can distinguish u and ū.
- Keep initial a/e as ܐ, adding a mark when required. Keep initial o as ܘ̇. Retain a final simple vowel after y or w, including a medial. Compare `beye` ܒ̱ܝܐ and `muwa` ܡܭܐ.
- Within a word normally omit the vowel letters for a and e. Keep the first o core as ܘ̇ and omit later simple o where allowed. In `doko` ܕܘ̇ܩ only the first o is visible. A retained simple o always carries the dot.
- Read `io/iyo/yo` as y plus o. Read `oi` as o plus an i tail. A first oi gives ܘ̇ܝ. A later oi with omitted o takes the profile's i tail.
- An `oo` consumes the first o position even if undotted. Inspect the next relevant a/e/o core, skipping neutral vowels and other isolated oo sequences. A following o establishes o harmony and dots the first written waw of the first oo, as in `doobonggo` ܕـܘ̇ܒܥܥ. In `cooha` ܫـܘܚ the oo alone establishes no o harmony. In `ao/eo` the o is a tail and consumes no o position.
- Initial diphthongs retain their initial vowel carrier. Word-initial `ii` is ܝܝ in both profiles. After a consonant, `ai/ei/ii` and `ao/eo/oo` follow the profile table below. A written u/ū before a falling i keeps its waw.

## 4. Decide which marks carry information

Track the underlying a/e/o harmony through the lexical material. An implied vowel counts even when the spelling omits both its letter and its mark. The vowels i/u/ū carry the current harmony forward. The ū still selects a back-series consonant. Treat isolated oo as described above.

| Decision | Example and explanation |
| --- | --- |
| An unresolved e takes a lower bar | `buyembi` ܒܘܝ̱ـܡܒܝ. The u is neutral and y does not identify e. |
| Consonants can establish e across a run | `bederembi` ܒܖܪܡܒܝ and `erdemungge` ܐܪܖܡܘܥܓ. The front-series d supplies the evidence. Check later syllables in the same harmony run. |
| Normally leave a unmarked | `ajige` ܐ̄ܙܝܓ needs an upper bar to prevent the later ge from suggesting e throughout. |
| Show a change to a after e or o | `hoifa` ܚܘ̇ܝܦ̄ and `goidambi` ܥܘ̇ܝܕ̄ܡܒܝ. The new a sets the harmony for what follows. |
| Suppress predictable suffix marks | In `niowanggiyan` ܢܝܘ̇ܭ̄ܥܓܝـܢ, the first a changes the harmony. The suffix `giyan` has no o form. |
| Show a vowel at final n | Write final na ܢ̄ and ne ܢ̱. With retained o write ܢܘ̇. After an earlier o, final no can be ܢ̈ as in `ono` ܘ̇ܢ̈. Closed n remains ܢ. |

An attached particle cannot establish the host's harmony. Grammatical endings generally need no harmony marks. A final vowel after n must remain visible even in `-cina`. See [boundary examples](morphology.md).

## 5. Render the requested profile

| Feature | `default` | `compatibility` |
| --- | --- | --- |
| Consonantal and medial w | ܭ | ܘ |
| Omitted simple a/e/o on y or w | Tatweel after y. Modified beth needs no placeholder. | Mark the omitted vowel directly with the upper bar, lower bar or two dots above. |
| Special i tail | ـܝ | ܝܝ |
| Special o tail | ـܘ | ܘܘ |
| `deyen` | ܖܝـܢ | ܖܝ̱ܢ |
| `ferguwecuke` | ܦܪܓܭܫܘܟ | ܦܪܓܘ̱ܫܘܟ |
| `niowanggiyan` | ܢܝܘ̇ܭ̄ܥܓܝـܢ | ܢܝܘ̇ܘ̄ܥܓܝ̄ܢ |
| Constructed mnemonic `yaboodeowiibiidii` | ܝـܒـܘܖـܘܭـܝܒـܝܖـܝ | ܝ̄ܒܘܘܖܘܘܘܝܝܒܝܝܖܝܝ |

Compatibility leaves written vowels alone, as in `muwa` ܡܘܐ. It uses the same lexical analysis as the default. The other combinations illustrated in the Chinese comparison section are design alternatives.

Full spelling is an independent choice within either profile. It marks eligible a/e, retains their letters in open syllables and writes simple o throughout. Closed a/e can still omit aleph. Compare `ba` ܒ̄ܐ with `bab` ܒ̄ܒ. Finish by appending the identified particles to the rendered host.
