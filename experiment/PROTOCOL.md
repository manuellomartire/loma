# Comparison protocol: LOMA, ABC and Python

*English · [Italiano](PROTOCOL.it.md)*

[README.md](README.md) measures whether an AI can write LOMA. This protocol measures the claim that matters more: whether LOMA is a **better** way for an AI to produce MIDI than what already exists. It is fixed before any data is collected, so that the results cannot shape the rules. **No run of this protocol has been made yet.**

## The three conditions

| Condition | Prompt | The model answers with | How it becomes MIDI |
|---|---|---|---|
| LOMA | [prompt.md](prompt.md) | a `.loma` file | `python3 -m loma compile` |
| ABC | [baselines/abc.md](baselines/abc.md) | an `.abc` file | `abc2midi FILE -o OUT` |
| Python | [baselines/python.md](baselines/python.md) | a Python program | `python3 FILE` writes `out.mid`, with the `mido` library |

The three prompts give the same three assignments. Only the words that name a LOMA construct change: "patterns" becomes "repeated accompaniment figures" and "micro-timing (`o=`)" becomes "micro-timing (some notes slightly early or late)". The LOMA prompt must teach the language, because no model knows it; the other two rely on what the model already knows. This difference is part of what is measured, and it is the reason why the size of the prompt is counted among the costs.

## Rules of a run

1. A new conversation for every piece and every condition, with nothing but the prompt. No system prompt, default settings; write down model, date, and the language of the prompt.
2. Save every answer as it is: `submissions/MODEL/CONDITION/PIECE/attemptN.EXT`.
3. Validate with the tool of the condition. A file is **valid** when the tool ends with status 0 and writes a MIDI file with at least one note. For ABC, a warning of `abc2midi` about the length of a bar counts as an error: LOMA refuses the same mistake.
4. If it is not valid, paste to the model **only** the output of the tool, and save the next answer. At most five attempts. Nothing is corrected by hand.
5. At least five runs for every model, piece and condition: a single run says nothing about a model that answers differently every time.
6. Write down the versions of `abc2midi`, `mido` and Python: unlike LOMA, their output can change with the version.

## What is measured

| Indicator | How |
|---|---|
| Valid at the first attempt | share of the runs |
| Attempts until valid | 1 to 5, or "never" |
| Compliance with the assignment | bars, instruments and the other requirements, counted on the MIDI file with the same program for the three conditions |
| Silent mistakes | bars whose notes do not add up to the meter, in the valid files: a tool that accepts them hides an error of the model |
| Cost | characters of the prompt and of every answer, summed over the attempts |
| Reproducibility | the same answer compiled 20 times, and on a second machine: one SHA-256 or more |
| Listening | by hand, without knowing the condition: the files are renamed by someone else |

## What would count against LOMA

The result is published whatever it is. LOMA has no case as a format for AIs if, for the same models, ABC or Python are valid at the first attempt more often, comply with the assignment as well, and cost fewer characters. Reproducibility alone is not enough: a Python program with fixed inputs and a pinned library version is reproducible too.

## What this protocol does not show

It uses three short assignments in one style, and a handful of models at one moment in time. It says nothing about long pieces, about other genres, or about models released later.
