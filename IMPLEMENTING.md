# Writing your own LOMA compiler

*English · [Italiano](IMPLEMENTING.it.md)*

The two compilers in this repository have the same author. A misreading of the specification can be in both, and no test here can find it. A compiler written by someone else, from the specification alone, is the one check the project cannot give itself. This page is for whoever wants to try.

## The rule that makes it worth something

**Work from [SPEC.md](SPEC.md) and [spec/grammar.ebnf](spec/grammar.ebnf). Do not read `loma/` or `js/loma.js`.** If you look at the code to settle a doubt, your compiler inherits its reading and stops being an independent check. When the specification does not answer a question, that is a finding: report it (see below) instead of guessing or looking.

Any language is fine. The algorithm needs only integers: no floating point is required anywhere.

## The three commands

The conformance runner drives a compiler through a command line:

```
CMD compile FILE -o OUT        status 0, writes the MIDI file
CMD expand FILE --json         status 0, canonical JSON of the events on standard output (SPEC §15)
CMD check FILE --json          status 1 if there are errors, JSON array of {"code", "line"} on standard output
```

## A path in steps

1. **The hand-derived vectors.** `conformance/hand/` has three small files with the expected bytes written and explained one by one, worked out from the specification and not produced by a compiler. Start with `minimal`.
2. **Language 0.1.** The cases `conformance/valid/0*.loma`. Compare your `expand --json` with the `.events.json` first: it is readable and tells you which event is wrong. The bytes come after.
3. **The later versions**, in order: `2xx` (0.2), `3xx` (0.3), `4xx` (1.0), `5xx` (1.1), `6xx` (1.2).
4. **The errors.** `conformance/errors/`. The specification requires only the first error of a file (MUST); the complete list is recommended (SHOULD):

   ```
   python3 conformance/run.py --cmd "./my-compiler" --first-error-only
   python3 conformance/run.py --cmd "./my-compiler"
   ```

A compiler that implements only up to a given version can still be measured: the cases of later versions fail, the others count.

## When your bytes differ

There are three possibilities, and only one of them is your bug:

- your compiler does not follow the specification: fix it;
- the specification can be read in two ways, and you chose the other one: **this is a defect of the specification**;
- the specification is clear, and the reference compiler does not follow it: **this is a defect of the reference compiler and of the suite**.

For the second and the third, open an issue with the "Specification ambiguity" template: the section of the specification, the smallest source that shows it, what you produce, what the suite expects, and how you read the text. Do not adapt silently to the suite: the disagreement is the result.

## Telling the project

Open an issue with the name of your compiler, its language, the versions of LOMA it covers and the output of `conformance/run.py`. An independent implementation that passes the suite will be listed in the README; so will the ambiguities it found.
