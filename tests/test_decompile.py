"""MIDI -> LOMA."""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from loma.api import compile_text, decompile
from loma.decompiler import DecompileError
from loma.midi_reader import MidiError, read_midi

NODE = shutil.which("node")


def smf(fmt, division, *tracks):
    out = b"MThd" + (6).to_bytes(4, "big") + fmt.to_bytes(2, "big") + len(tracks).to_bytes(2, "big") + division.to_bytes(2, "big")
    for body in tracks:
        out += b"MTrk" + len(body).to_bytes(4, "big") + body
    return out


class RoundTrip(unittest.TestCase):
    def test_every_conformance_file_survives_byte_for_byte(self):
        paths = sorted(glob.glob(os.path.join(ROOT, "conformance", "valid", "*.mid")))
        self.assertGreaterEqual(len(paths), 90)
        for path in paths:
            with open(path, "rb") as f:
                data = f.read()
            src, warnings = decompile(data)
            self.assertEqual(warnings, [], os.path.basename(path))
            self.assertEqual(compile_text(src)[1], data, os.path.basename(path))

    def test_decompiled_source_is_stable(self):
        with open(os.path.join(ROOT, "conformance", "valid", "404_showcase.mid"), "rb") as f:
            data = f.read()
        first, _ = decompile(data)
        second, _ = decompile(compile_text(first)[1])
        self.assertEqual(first, second)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "x.loma")
            mid = os.path.join(ROOT, "conformance", "valid", "011_example.mid")
            r = subprocess.run([sys.executable, "-m", "loma", "decompile", mid, "-o", out], cwd=ROOT, capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            h1 = subprocess.run([sys.executable, "-m", "loma", "hash", out], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            with open(mid[:-4] + ".sha256", encoding="utf-8") as f:
                self.assertEqual(h1, f.read().strip())
            bad = os.path.join(tmp, "bad.mid")
            with open(bad, "wb") as f:
                f.write(b"not midi")
            self.assertEqual(subprocess.run([sys.executable, "-m", "loma", "decompile", bad], cwd=ROOT, capture_output=True).returncode, 2)


class ForeignFiles(unittest.TestCase):
    def test_format_0_running_status_and_other_division(self):
        # 96 ticks per quarter; note-on, then the note-off as a running-status note-on with velocity 0
        body = (b"\x00\xff\x51\x03\x07\xa1\x20" b"\x00\x90\x3c\x64" b"\x60\x3c\x00" b"\x00\xb0\x07\x50"
                b"\x00\xe0\x00\x40" b"\x00\xff\x2f\x00")
        src, warnings = decompile(smf(0, 96, body))
        self.assertIn("track ch1 ch=1 program=0", src)
        self.assertIn("at 0 ch1 C4 d=480 v=100", src)
        self.assertIn("at 480 ch1 cc7=80", src)
        self.assertIn("at 480 ch1 bend=0", src)
        self.assertIn("tempo 120", src)
        self.assertIn("bar C len=/#480", src)
        # the file has neither a program change nor a track name: LOMA writes both, and says so
        self.assertEqual(warnings, ["channel 1 does not start with a program change at tick 0: program 0 is written there",
                                    "track name (none) cannot be kept: 'ch1' used"])
        compile_text(src)

    def test_lossy_content_is_reported(self):
        body = (b"\x00\xff\x51\x03\x07\xa1\x21"          # 500001 us: not an integer BPM
                b"\x00\xc0\x05" b"\x00\x90\x3c\x64" b"\x00\x90\x3c\x64"       # duplicate note
                b"\x00\xd0\x10" b"\x00\xf0\x02\x01\xf7" b"\x00\xc0\x06"       # aftertouch, sysex, 2nd program
                b"\x83\x60\x80\x3c\x00" b"\x00\x80\x3c\x00" b"\x00\x90\x40\x64"  # last note never ends
                b"\x83\x60\xff\x2f\x00")
        src, warnings = decompile(smf(1, 480, body))
        text = "\n".join(warnings)
        for needle in ("not an integer BPM", "duplicate note", "aftertouch", "system exclusive",
                       "no note-off"):
            self.assertIn(needle, text)
        self.assertIn("program=5", src)
        self.assertRegex(src, r"(?m)^at [0-9]+ \w+ program=6$")       # since 1.2 a later program change is kept
        self.assertTrue(src.startswith("loma 1.2\n"))
        compile_text(src)

    def test_drums_and_unknown_drum_pitch(self):
        body = b"\x00\x99\x24\x64" b"\x10\x89\x24\x00" b"\x00\x99\x23\x64" b"\x10\x89\x23\x00" b"\x00\xff\x2f\x00"
        src, _ = decompile(smf(0, 480, body))
        self.assertIn("track drumkit drums", src)
        self.assertIn("at 0 drumkit kick d=16", src)
        self.assertIn("at 16 drumkit m35 d=16", src)
        compile_text(src)

    def test_track_names_are_made_valid_and_unique(self):
        def track(name, ch):
            return b"\x00\xff\x03" + bytes([len(name)]) + name + bytes([0x00, 0x90 | ch, 60, 100, 0x10, 0x80 | ch, 60, 0, 0x00, 0xff, 0x2f, 0x00])
        src, _ = decompile(smf(1, 480, b"\x00\xff\x2f\x00", track(b"Piano", 0), track(b"Piano", 1), track(b"bar", 2), track(b"1 x", 3)))
        for needle in ("track Piano ch=1", "track Piano_2 ch=2", "track ch3 ch=3", "track ch4 ch=4"):
            self.assertIn(needle, src)
        compile_text(src)

    def test_a_program_change_is_never_moved_in_time(self):
        def body(*programs):                    # a named track with a note of 960 ticks and program changes at the given ticks
            out, now = b"\x00\xff\x03\x01P", 0
            # in the order LOMA writes at one tick: note-off, program change, note-on
            events = sorted([(tick, 1, bytes([0xC0, p])) for tick, p in programs] + [(0, 2, b"\x90\x3c\x64"), (960, 0, b"\x80\x3c\x40")])
            for tick, _, data in events:
                delta = tick - now
                out += (bytes([0x80 | (delta >> 7), delta & 0x7F]) if delta > 127 else bytes([delta])) + data
                now = tick
            return out + b"\x00\xff\x2f\x00"
        conductor = b"\x00\xff\x58\x04\x04\x02\x18\x08\x00\xff\x51\x03\x07\xa1\x20\x87\x40\xff\x2f\x00"

        midi = smf(1, 480, conductor, body((0, 5), (480, 6), (960, 7)))
        src, warnings = decompile(midi)                         # written by LOMA rules: nothing is lost
        self.assertEqual(warnings, [])
        self.assertIn("track P ch=1 program=5\n", src)
        self.assertIn("at 480 P program=6\n", src)
        self.assertIn("at 960 P program=7\n", src)
        self.assertEqual(compile_text(src)[1], midi)

        src, warnings = decompile(smf(1, 480, conductor, body((480, 5))))      # the first program change comes late
        self.assertIn("track P ch=1 program=0\n", src)
        self.assertIn("at 480 P program=5\n", src)
        self.assertEqual(warnings, ["channel 1 does not start with a program change at tick 0: program 0 is written there"])
        events = [(e.tick, e.data["program"]) for e in compile_text(src)[0].events if e.kind == "program"]
        self.assertEqual(events, [(480, 5)])

    def test_changed_text_is_reported(self):
        def meta(kind, text):
            return b"\x00\xff" + bytes([kind, len(text)]) + text
        note = b"\x00\xc0\x00\x00\x90\x3c\x64\x10\x80\x3c\x00\x00\xff\x2f\x00"
        tempo = b"\x00\xff\x51\x03\x07\xa1\x20"
        conductor = b"\x00\xff\x03\x01T" + tempo + b"\x00\xff\x2f\x00"
        changed = "some text was changed: LOMA text cannot hold double quotes, line breaks or invalid UTF-8"
        for lyric, written in ((b'he"llo', "he'llo"), (b"two\nlines", "two lines"), (b"bad\xff", "bad\ufffd")):
            src, warnings = decompile(smf(1, 480, conductor, meta(3, b"P") + meta(5, lyric) + note))
            self.assertIn('at 0 P "%s"\n' % written, src)
            self.assertEqual(warnings, [changed], lyric)
            compile_text(src)
        src, warnings = decompile(smf(1, 480, conductor, meta(3, b"P") + meta(5, "caf\u00e8 it's".encode("utf-8")) + note))
        self.assertEqual(warnings, [])                          # text that LOMA can hold is not reported
        src, warnings = decompile(smf(1, 480, b'\x00\xff\x03\x03a"b' + tempo + b"\x00\xff\x2f\x00", meta(3, b"P") + note))
        self.assertIn("title \"a'b\"\n", src)
        self.assertEqual(warnings, [changed])

    def test_changed_track_names_are_reported(self):
        note = b"\x00\xc0\x00\x00\x90\x3c\x64\x10\x80\x3c\x00\x00\xff\x2f\x00"
        src, warnings = decompile(smf(1, 480, b"\x00\xff\x51\x03\x07\xa1\x20\x00\xff\x2f\x00", b"\x00\xff\x03\x07Piano 1" + note))
        self.assertIn("track ch1 ch=1 program=0\n", src)
        self.assertEqual(warnings, ["track name 'Piano 1' cannot be kept: 'ch1' used"])

    @unittest.skipIf(NODE is None, "Node.js is not installed")
    def test_javascript_agrees_on_foreign_files(self):
        def meta(kind, text):
            return b"\x00\xff" + bytes([kind, len(text)]) + text
        note = b"\x00\x90\x3c\x64\x10\x80\x3c\x00"
        end = b"\x00\xff\x2f\x00"
        files = [smf(0, 96, b"\x00\x90\x3c\x64\x60\x3c\x00" + end),
                 smf(1, 480, end, meta(3, b"Piano 1") + b"\x83\x60\xc0\x05" + note + end),
                 smf(1, 480, meta(3, b'a"b') + end, meta(3, b"P") + b"\x00\xc0\x09" + meta(5, b"x\ny") + meta(5, b"\xff") + note + b"\x00\xc0\x0a" + end),
                 smf(1, 480, end, b"\x00\xc9\x08\x00\x99\x24\x64\x10\x89\x24\x00" + end, meta(3, b"bar") + b"\x00\xb1\x07\x50\x00\xc1\x03" + end),
                 # a time signature whose denominator is 2 to the 255th: found by tools/fuzz_midi.py
                 smf(1, 480, b"\x00\xff\x58\x04\x04\xff\x18\x08" + end, b"\x00\xc0\x00" + note + end)]
        script = ("const fs = require('fs'), l = require(process.argv[1]);"
                  "process.stdout.write(JSON.stringify(process.argv.slice(2).map((p) => l.decompile(new Uint8Array(fs.readFileSync(p))))));")
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i, data in enumerate(files):
                paths.append(os.path.join(tmp, "%d.mid" % i))
                with open(paths[-1], "wb") as f:
                    f.write(data)
            r = subprocess.run([NODE, "-e", script, os.path.join(ROOT, "js", "loma.js")] + paths, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout.decode("utf-8"))
        for data, js in zip(files, got):
            source, warnings = decompile(data)
            self.assertEqual((js["source"], js["warnings"]), (source, warnings))
            self.assertTrue(warnings)

    def test_errors(self):
        with self.assertRaises(MidiError):
            read_midi(b"RIFF")
        with self.assertRaises(MidiError):
            read_midi(smf(2, 480, b"\x00\xff\x2f\x00"))
        with self.assertRaises(MidiError):
            read_midi(smf(1, 0xE728, b"\x00\xff\x2f\x00"))
        with self.assertRaises(MidiError):
            read_midi(smf(1, 480, b"\x00\x90\x3c"))
        with self.assertRaises(MidiError):
            read_midi(smf(1, 480, b"\x00\x3c\x40"))
        with self.assertRaises(DecompileError):
            decompile(smf(0, 100, b"\x01\x90\x3c\x64" b"\x01\x80\x3c\x00" b"\x00\xff\x2f\x00"))


if __name__ == "__main__":
    unittest.main()

    def test_one_exception_type_covers_every_refusal(self):
        self.assertTrue(issubclass(DecompileError, MidiError))

    def test_a_huge_time_signature_denominator_is_written_in_full(self):
        data = smf(1, 480, b"\x00\xff\x58\x04\x04\xff\x18\x08\x00\xff\x2f\x00", b"\x00\xc0\x00\x00\x90\x3c\x64\x10\x80\x3c\x00\x00\xff\x2f\x00")
        source, warnings = decompile(data)
        self.assertEqual(warnings, ["time signature 4/%d is not supported: 4/4 used" % 2 ** 255])
        compile_text(source)


class DamagedFiles(unittest.TestCase):
    def test_damaged_files_are_refused_or_decompiled_never_anything_else(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "fuzz_midi.py"), "--count", "800", "--seed", "2026",
                            "--node", NODE], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
