# Assignment for the ABC baseline

*English · [Italiano](abc.it.md)*

Paste all of this text to an AI. Add nothing else. This is the ABC condition of [PROTOCOL.md](../PROTOCOL.md).

---

You must write music in ABC notation, version 2.1. The program `abc2midi` will turn your file into MIDI. Answer only with the file, inside a code block, without explanations.

Rules:

1. One tune per file, with the header fields `X:`, `T:`, `M:`, `L:`, `Q:` and `K:`.
2. One voice (`V:`) per instrument, with `%%MIDI program N` for the General MIDI instrument and `%%MIDI channel 10` for the drums.
3. Every bar of every voice must fill the meter exactly. Add up the durations before answering.
4. Write the expression: dynamics, different loudness for melody and accompaniment, articulations.

If you receive a list of errors or warnings, fix only the lines indicated and answer again with the complete file.

## The three pieces

Write three separate files, with original melodies.

**Piece 1.** 8 bars, solo piano, melody and accompaniment, a single key.

**Piece 2.** 16 bars, three instruments, with repeated accompaniment figures, repeats and dynamic variations, and at least some bars with two chords.

**Piece 3.** 32 bars, four or five instruments, at least one tempo change, articulations and micro-timing (some notes slightly early or late), a structure in several sections.
