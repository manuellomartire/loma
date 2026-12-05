# Changelog

*English · [Italiano](CHANGELOG.it.md)*

The versions of the language are cumulative: a file that is valid in one version produces the same bytes if it declares a later one. The compiler accepts `loma 0.1`, `0.2`, `0.3`, `1.0`, `1.1` and `1.2`.

## Compiler 1.3.1

The language does not change: every valid file gives the same bytes as with 1.3.0.

- **Damaged MIDI files.** New `tools/fuzz_midi.py`: it damages MIDI files at random and checks that the reader and the decompiler either answer or refuse with a clear error, and that Python and JavaScript agree. It found one difference, now fixed: for a time signature with a denominator larger than 2^53 the JavaScript decompiler wrote the number of the warning in exponential form.
- `DecompileError` is now a kind of `MidiError`: one `except MidiError` catches every refusal of `loma.api.decompile`.
- **Vectors worked out by hand.** `conformance/hand/` has three files whose expected bytes are derived from the specification and explained one by one; `conformance/run.py` checks them before the other cases.
- Documentation: the lossless round trip is stated for MIDI written by LOMA, and what happens to other MIDI files is listed; a status note in the README; `CONTRIBUTING.md`; `IMPLEMENTING.md` for whoever writes an independent compiler; issue and pull request templates.
- Experiment: `experiment/PROTOCOL.md` fixes, before any data, how to compare LOMA with ABC notation and with a Python program; the two baseline prompts are in `experiment/baselines/`.
- Continuous integration: Python 3.10 and 3.11 and Node.js 18 added; actions pinned to a commit and updated by Dependabot; the version of `build` pinned in the release workflow.

## 1.2 (compiler 1.3.0)

Language:

- **Section variants.** `section verse2 from verse` copies a section; inside it, `bar N CHORDS` replaces a whole bar and `bar N` without chords replaces only the tracks written under it.
- **Ornaments** in the braces of a note or a chord: `grace=PITCH` (acciaccatura), `trill` (on drums: a roll), `arp` (rolled chord). Every length is fixed in ticks by the specification.
- **Program changes.** `program=N` in the content of a line and `at TICK TRACK program=N`: a track can change instrument during the piece. New event type `program` in the canonical JSON.
- **Percussion.** A name for each of the 47 keys of the General MIDI percussion map (`clap`, `rim`, `cowbell`, `tamb`, `triangle`, ...).
- Files that declare `loma 1.1` or earlier give the same bytes as before.

Tools:

- Conformance suite: 6 new valid cases (`6xx`) and 10 new error cases.
- `loma decompile` keeps the program changes after the first one (it declares `loma 1.2` only when the file has them). A program change is never moved in time: only one at tick 0, as the first event of its channel, becomes the program of the track.
- `loma decompile` reports every change it has to make to a MIDI file that was not written by LOMA: text with double quotes, line breaks or invalid UTF-8, track names that are missing or not valid, a channel without a program at the start.
- Playground: sampled instruments where the page can load them, download of the audio as a WAV file. When the source has errors or has changed, the page says that the piece shown is the last one that compiled. Links and files that are too large are refused. Steps to open the MIDI file in FL Studio and choose the sounds there.
- New example `examples/serenata.loma`; the assignment for the AIs teaches `loma 1.2`.

## 1.1 (compiler 1.2.0)

Language:

- **Meter changes.** Bar option `meter=N/D`: the meter changes from that bar to the end of its section. Every section starts in the meter of the header, so the length of a bar depends only on the text of its section.
- **Key changes.** Bar option `key=K`, with the same scope. It writes a Key Signature and does not change the notes.
- **Several voices on one track.** A track may have several lines in a bar: each line is an independent voice that fills the bar on its own. Ties stay inside a voice; duplicates and overlaps are checked among all the voices.
- `at TICK meter=N/D` and `at TICK key=K`, used by `loma decompile` to keep the signatures of a MIDI file.
- New event types `meter` and `key` in the canonical JSON, sorted before `tempo` in the same tick.
- Files that declare `loma 1.0` or earlier give the same bytes as before.

Tools:

- Conformance suite: 7 new valid cases (`5xx`) and 10 new error cases.
- `loma decompile` keeps time and key signature changes (it declares `loma 1.1` only when the file has them).
- The assignment for the AIs teaches `loma 1.1` and is more explicit about the mistakes seen in the first pieces written by other models (bars with two chords, `|`, pattern length).
- New example `examples/carillon.loma`; first pieces by other models in `experiment/submissions/`.

## Compiler 1.1.0 (language 1.0)

The bytes produced by valid files do not change. What changes is which errors are reported for invalid files.

- **Errors in one round.** Syntax errors and the bar checks on the readable lines are reported together (before, content errors appeared only after all the syntax had been fixed). The rules are in SPEC §13.1; ties, duplicate notes and limits are still checked only on a syntactically clean file.
- **Suggestions.** A mistyped name proposes the right one: `unknown chord 'Cmaj'. Did you mean 'C'?`, and the same for tracks, patterns, swings, voicings, sections, drum names and commands. In the JSON form the field is `did_you_mean`.
- A track line without `:` after the name has a message that says so.
- Conformance suite: 7 new `X_mixed_*` cases; `X_syntax_before_semantics` became `X_syntax_and_semantics`; the expected list of `E007_tuplets` changes.
- Playground: a Compile button (or Ctrl/⌘+Enter) instead of compiling while typing, links to the repository and to the specification, shareable link of the piece, "copy the errors", a button for the light or dark theme, preview for social networks.
- Documentation in English and in Italian for the changelog, the conformance suite, the experiment and the assignment for the AIs. The report of the experiment is in English.
- Tests on Linux, Windows and macOS; `.gitattributes` to keep the bytes of the suite files on every system.

## 1.0

Language:

- Lyrics: `"text"` in the content of a line (Lyric meta event).
- Numeric pitches `mN`, valid on every track.
- `at` with `ccN=V`, `bend=V`, `"text"` and `tempo=BPM`.
- Numbers limited to 9 digits (`E018`).
- Reserved words cannot be used as names (`E019`).
- Only space and tab are spaces; only ASCII digits are numbers.
- New errors: `E020` (construct of a later version), `E021` (number of segments).
- Limit of 100000 bars and of 1000000 control events after expansion.

Tools:

- `loma decompile`: from MIDI to LOMA, lossless for the files produced by LOMA.
- Reading from standard input with `-`.
- Second implementation in JavaScript (`js/loma.js`).
- Public conformance suite (`conformance/`) with its checking program.
- Comparison of the two implementations on random files (`tools/fuzz_compare.py`).
- EBNF grammar (`spec/grammar.ebnf`), specification in Italian and in English.
- Syntax highlighting for Visual Studio Code.
- Web playground (`docs/index.html`): editor, errors, playback on a piano roll, conversion between LOMA and MIDI in both directions, all in the browser.
- The JavaScript compiler also works in the browser and has its own decompiler (`node js/loma.js decompile`).

## 0.3

- Extended chords: `5 6 m6 dim7 m7b5 mmaj7 7sus4 7b9 7#9 add9 madd9 9 maj9 m9 11 m11 13`.
- Inversions `^K` and bass `/X`.
- Tones `0` (bass), `9`, `11`, `16`, `18`; octave signs `+` and `-`.
- `voicing` and `*NAME` in the content of a line.

## 0.2

- Control change `ccN=V`, pitch bend `bend=V`, ramps `A>B/D`.
- Line velocity ramp `v=N>M`.
- `swing` as an explicit table of offsets.
- Content of a line on several lines.
- Segments `|`: different content for each chord of the bar.
- Pattern lists `use A,B` and variants `pattern ... from`.
- Quintuplets `q` and irregular groups `xA/B`.
- Nestable `repeat` blocks.

## 0.1

- Notes, rests, chords, ties, attributes `v o d a`, pedal, drums.
- Patterns that adapt to the chord, sections, `play`, transposition, `at` for notes.
- Tempo changes and tempo ramps.
- Canonical MIDI, ordering of the events, canonical JSON, errors `E001`–`E019`.

Differences of behaviour from the first 0.1 compiler, all on invalid files: errors are always sorted by line; a wrong header is reported alone; a global statement inside a section is reported only once. The bytes produced by valid files have not changed.
