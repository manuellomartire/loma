# Assignment for the Python baseline

*English · [Italiano](python.it.md)*

Paste all of this text to an AI. Add nothing else. This is the Python condition of [PROTOCOL.md](../PROTOCOL.md).

---

You must write music as a Python 3 program that uses the `mido` library and writes a Standard MIDI File named `out.mid`. Answer only with the program, inside a code block, without explanations.

Rules:

1. Only the standard library and `mido`. No other library, no network, no input.
2. Format 1, 480 ticks per quarter note, one track per instrument, drums on channel 10, a program change at the start of every track, tempo and time signature in the first track.
3. No randomness and no dependence on the clock: the program must write the same bytes every time it runs.
4. Every bar of every instrument must fill the meter exactly.
5. Write the expression: different velocities for melody and accompaniment, articulations.

If you receive an error message, fix the program and answer again with the complete program.

## The three pieces

Write three separate programs, with original melodies.

**Piece 1.** 8 bars, solo piano, melody and accompaniment, a single key.

**Piece 2.** 16 bars, three instruments, with repeated accompaniment figures, repeats and dynamic variations, and at least some bars with two chords.

**Piece 3.** 32 bars, four or five instruments, at least one tempo change, articulations and micro-timing (some notes slightly early or late), a structure in several sections.
