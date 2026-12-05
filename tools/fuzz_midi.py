#!/usr/bin/env python3
"""Fuzz test of the MIDI reader and of the decompiler with damaged and arbitrary files.

tools/fuzz_compare.py generates LOMA sources; this program generates the other kind of input the
project reads: bytes that claim to be a Standard MIDI File. It starts from the MIDI files of the
conformance suite and from a few files in other styles, damages them at random, and checks that:

  1. each file is either decompiled or refused with a MidiError: no other exception, no hang;
  2. the source of a decompiled file compiles (or exceeds a limit of the language, E018);
  3. the JavaScript implementation gives the same answer: the same source and warnings, or the
     same refusal.

    python3 tools/fuzz_midi.py --count 3000 --seed 1 [--node node] [--keep DIR]

Exit status 0 if every file passes, 1 otherwise. Without Node.js only points 1 and 2 are checked."""
import argparse
import glob
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from loma.api import compile_text, decompile
from loma.errors import LomaErrors
from loma.midi_reader import MidiError

SLOW = 10.0     # seconds: a single small file must never take this long


def chunk(tag, body):
    return tag + len(body).to_bytes(4, "big") + body


def smf(fmt, division, *tracks):
    return chunk(b"MThd", fmt.to_bytes(2, "big") + len(tracks).to_bytes(2, "big") + division.to_bytes(2, "big")) + \
        b"".join(chunk(b"MTrk", t) for t in tracks)


END = b"\x00\xff\x2f\x00"
FOREIGN = [
    # format 0, running status, note-on with velocity 0 as note-off
    smf(0, 96, b"\x00\xff\x51\x03\x07\xa1\x20\x00\x90\x3c\x64\x30\x3e\x64\x30\x3c\x00\x00\x3e\x00" + END),
    # sysex, aftertouch, channel pressure, pitch bend, text events, a second program change
    smf(1, 480, b"\x00\xff\x03\x04Song\x00\xff\x58\x04\x06\x03\x18\x08\x00\xff\x59\x02\xfd\x01\x00\xff\x51\x03\x0b\x71\xb0" + END,
        b"\x00\xff\x03\x05Lead \x00\xf0\x03\x7e\x7f\xf7\x00\xc0\x05\x00\xb0\x07\x64\x00\xe0\x00\x40\x00\x90\x40\x50\x10\xa0\x40\x20"
        b"\x10\xd0\x30\x20\x80\x40\x00\x00\xff\x05\x02la\x00\xc0\x06\x00\xff\x01\x03abc" + END,
        b"\x00\xff\x03\x05Drums\x00\x99\x24\x7f\x00\x99\x26\x50\x60\x89\x24\x00\x00\x89\x26\x00\x00\xff\x06\x01m" + END),
    # an odd time division, an unknown chunk, two tracks on the same channel
    chunk(b"MThd", b"\x00\x01\x00\x02\x00\x78") + chunk(b"XTRA", b"abc") + chunk(b"MTrk", b"\x00\x90\x30\x40\x78\x80\x30\x40" + END)
    + chunk(b"MTrk", b"\x3c\x90\x34\x40\x3c\x80\x34\x40\x00\xff\x7f\x02\x00\x01" + END),
]


def chunks_of(data):
    """[(start, tag, length)] of the chunks that can be walked from the start of the file."""
    out, i = [], 0
    while i + 8 <= len(data):
        length = int.from_bytes(data[i + 4:i + 8], "big")
        out.append((i, bytes(data[i:i + 4]), length))
        i += 8 + length
    return out


def repair(data):
    """Rewrite the chunk lengths and the track count so that the damage inside the chunks is reached."""
    out, i, tracks = bytearray(), 0, 0
    pieces = []
    while i + 8 <= len(data):
        tag = bytes(data[i:i + 4])
        j = data.find(b"MTrk", i + 8)
        end = j if j >= 0 else len(data)
        pieces.append((tag, bytes(data[i + 8:end])))
        i = end
    for tag, body in pieces:
        if tag == b"MThd":
            body = (body + b"\x00" * 6)[:6]
        elif tag == b"MTrk":
            tracks += 1
        out += chunk(tag, body)
    if out[:4] == b"MThd" and len(out) >= 14:
        out[10:12] = min(tracks, 0xFFFF).to_bytes(2, "big")
    return bytes(out)


INTERESTING = [0x00, 0x01, 0x7F, 0x80, 0x81, 0x8F, 0x90, 0x99, 0xB0, 0xC0, 0xE0, 0xF0, 0xF7, 0xFF, 0x2F, 0x51, 0x58, 0x59, 0x03, 0x05]


def mutate(rng, seeds):
    data = bytearray(rng.choice(seeds))
    for _ in range(rng.choice([1, 1, 1, 2, 3, 5, 12])):
        kind = rng.randrange(9)
        at = rng.randrange(len(data)) if data else 0
        if kind == 0 and data:
            data[at] ^= 1 << rng.randrange(8)
        elif kind == 1 and data:
            data[at] = rng.choice(INTERESTING) if rng.random() < 0.7 else rng.randrange(256)
        elif kind == 2:
            data[at:at] = bytes(rng.choice(INTERESTING) for _ in range(rng.randint(1, 4)))
        elif kind == 3 and data:
            del data[at:at + rng.randint(1, 6)]
        elif kind == 4 and data:
            del data[at:]
        elif kind == 5 and data:
            piece = data[at:at + rng.randint(1, 40)]
            where = rng.randrange(len(data))
            data[where:where] = piece
        elif kind == 6:
            other = rng.choice(seeds)
            cut = rng.randrange(len(other))
            data[at:] = other[cut:]
        elif kind == 7 and len(data) > 14:      # a huge or a tiny number where a length or a count is
            where = rng.choice([4, 8, 10, 12, 18] + [c[0] + 4 for c in chunks_of(data)])
            value = rng.choice([0, 1, 2, 6, 0x7F, 0x80, 0xFF, 0xFFFF, 0x7FFFFFFF, 0xFFFFFFFF])
            size = 2 if where in (8, 10, 12) else 4
            data[where:where + size] = (value & (0xFFFF if size == 2 else 0xFFFFFFFF)).to_bytes(size, "big")
        elif kind == 8 and data:                # a long run of the same event
            piece = data[at:at + rng.randint(2, 8)]
            data[at:at] = piece * rng.randint(2, 200)
    data = bytes(data)
    return repair(data) if rng.random() < 0.6 else data


def reference(data):
    start = time.time()
    try:
        source, warnings = decompile(data)
    except MidiError as e:
        return {"error": str(e)}, time.time() - start
    answer = {"source": source, "warnings": warnings}
    try:
        compile_text(source)
    except LomaErrors as e:
        codes = sorted({x.code for x in e.errors})
        if codes != ["E018"]:
            answer["bug"] = "the decompiled source does not compile: " + e.errors[0].format()
    return answer, time.time() - start


NODE_DRIVER = r"""
const fs = require('fs'), path = require('path');
const loma = require(process.argv[1]);
const dir = process.argv[2], out = {};
for (const name of fs.readdirSync(dir)) {
  if (!name.endsWith('.mid')) continue;
  try {
    const r = loma.decompile(new Uint8Array(fs.readFileSync(path.join(dir, name))));
    out[name] = { source: r.source, warnings: r.warnings };
  } catch (e) {
    if (!(e instanceof loma.MidiError)) out[name] = { crash: String(e && e.stack || e) };
    else out[name] = { error: e.message };
  }
}
process.stdout.write(JSON.stringify(out));
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fuzz test of the MIDI reader and of the decompiler.")
    ap.add_argument("--count", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--node", default=shutil.which("node"))
    ap.add_argument("--keep", help="directory where the failing files are copied")
    args = ap.parse_args(argv)

    rng = random.Random(args.seed)
    seeds = list(FOREIGN)
    for path in sorted(glob.glob(os.path.join(ROOT, "conformance", "valid", "*.mid"))):
        with open(path, "rb") as f:
            seeds.append(f.read())
    files = {"seed%03d.mid" % i: data for i, data in enumerate(seeds)}
    for i in range(args.count):
        files["fuzz%06d.mid" % i] = mutate(rng, seeds) if rng.random() < 0.97 else bytes(rng.randrange(256) for _ in range(rng.randint(0, 80)))

    failures, expected, decompiled = [], {}, 0
    for name, data in files.items():
        try:
            answer, seconds = reference(data)
        except RecursionError:
            raise
        except Exception as e:                  # anything that is not a MidiError is a defect
            failures.append((name, "Python raised %s: %s" % (type(e).__name__, e)))
            continue
        if seconds > SLOW:
            failures.append((name, "Python took %.1f seconds" % seconds))
        if "bug" in answer:
            failures.append((name, answer.pop("bug")))
        decompiled += "source" in answer
        expected[name] = answer

    if args.node:
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in files.items():
                with open(os.path.join(tmp, name), "wb") as f:
                    f.write(data)
            r = subprocess.run([args.node, "-e", NODE_DRIVER, os.path.join(ROOT, "js", "loma.js"), tmp], capture_output=True, timeout=1800)
        if r.returncode != 0:
            print(r.stderr.decode("utf-8", "replace"))
            return 1
        got = json.loads(r.stdout.decode("utf-8"))
        for name, answer in expected.items():
            if "crash" in got[name]:
                failures.append((name, "JavaScript raised " + got[name]["crash"].splitlines()[0]))
            elif got[name] != answer:
                failures.append((name, "Python and JavaScript differ: %r / %r" % (str(answer)[:120], str(got[name])[:120])))

    for name, why in failures[:20]:
        print("FAIL %s: %s" % (name, why))
    if args.keep and failures:
        os.makedirs(args.keep, exist_ok=True)
        for name, _ in failures:
            with open(os.path.join(args.keep, name), "wb") as f:
                f.write(files[name])
    if failures:
        print("%d of %d files failed" % (len({n for n, _ in failures}), len(files)))
        return 1
    print("OK: %d files (%d decompiled, %d refused)%s" % (len(files), decompiled, len(files) - decompiled,
                                                      ", identical in JavaScript" if args.node else ", JavaScript not checked"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
