# Contributing to LOMA

*English · [Italiano](CONTRIBUTING.it.md)*

LOMA promises one thing: the same source gives the same bytes. Every rule here exists to keep that promise checkable.

## Before you start

- A bug, a doubt about the specification or a proposal: open an issue first. For a point where `SPEC.md` can be read in two ways, use the "Specification ambiguity" template: these reports are the most useful ones the project can receive.
- You are writing your own compiler: read [IMPLEMENTING.md](IMPLEMENTING.md).

## The checks

```
python3 -m unittest discover -s tests
python3 conformance/run.py --cmd "python3 -m loma"
python3 conformance/run.py --cmd "node js/loma.js"
python3 tools/fuzz_compare.py --count 5000
python3 tools/fuzz_midi.py --count 5000
```

All of them must pass. Python 3.9 or later and Node.js 18 or later; no other dependency.

## Rules for a change

1. **Both implementations together.** A change of behaviour goes into `loma/` and into `js/loma.js` in the same pull request, with the same error codes, lines and messages.
2. **The specification first.** If the behaviour changes, `SPEC.md` and `SPEC.it.md` change in the same pull request. Code that does something the specification does not say is a bug, even when it looks reasonable.
3. **The expected files are not regenerated to make a test pass.** `tools/make_conformance.py` rewrites the expected bytes from the reference compiler: running it is a change of the specification. A pull request that changes an existing `.mid` or `.sha256` must say why in its description.
4. **Old files keep their bytes.** A new construct needs a new language version in the header (`loma 1.3`); under an older header it is error `E020`.
5. **No randomness, no floating point, no dependence on the platform** in anything that reaches the events or the bytes.
6. **Documents in two languages.** `X.md` is English, `X.it.md` is Italian, with the same structure.

## Commits and pull requests

- One subject per commit, and a message that says what changes and why: "decompiler: keep lyrics of a drums track without notes", not "fix" or "update".
- One subject per pull request. A pull request that changes the language, the playground and the documentation together cannot be reviewed.
- The tests run on every push and pull request (Linux, Windows, macOS; Python 3.9 to 3.13; Node.js 18 and 22). A pull request is merged when they are green.

## Versions

- **Language** (`loma X.Y` in the header): grows only by adding. A file valid in one version gives the same bytes in every later one.
- **Compiler** (`loma --version`): `MAJOR.MINOR.PATCH`. A new language version raises MINOR; fixes and tools that do not change the bytes of any valid file raise PATCH.
- A release is a tag `vX.Y.Z` on a commit whose tests are green, with its section in `CHANGELOG.md`.
