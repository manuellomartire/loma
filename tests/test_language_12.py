"""LOMA 1.2: section variants, ornaments, program changes, percussion names. Expected values are computed by hand."""
import glob
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from loma.api import compile_text, decompile
from loma.errors import LomaErrors
from loma.model import DRUMS, DRUMS_12

H = "loma 1.2\ntempo 120\nmeter 4/4\ntrack P ch=1 program=0\n"          # lines 1-4; 'section s' is line 5
HK = H + "track K drums\n"


def song(body, head=H, tail="play s\n"):
    return head + "section s\n" + body + "end\n" + tail


def errs(text):
    try:
        compile_text(text)
    except LomaErrors as e:
        return [(x.code, x.line) for x in e.errors]
    return []


def notes(text, track="P"):
    """[(start, end, pitch, velocity)] of a track in the order of the note-on events."""
    compiled, _ = compile_text(text)
    index = compiled.track_names.index(track)
    on, out = {}, []
    for e in compiled.events:
        if e.track != index:
            continue
        if e.kind == "note_on":
            on.setdefault(e.pitch, []).append((e.tick, e.data["vel"], len(out)))
            out.append(None)
        elif e.kind == "note_off":
            start, vel, slot = on[e.pitch].pop(0)
            out[slot] = (start, e.tick, e.pitch, vel)
    return out


class Trill(unittest.TestCase):
    def test_half_note(self):
        # 960 written, 864 sounding: 864 // 60 = 14, even, so 13 notes; the last one takes what is left
        got = notes(song("  bar C\n    P: D5/2{trill} r/2\n"))
        want = [(60 * j, 60 * j + 60, 74 if j % 2 == 0 else 76, 80) for j in range(12)] + [(720, 864, 74, 80)]
        self.assertEqual(got, want)

    def test_short_notes(self):
        self.assertEqual(notes(song("  bar C\n    P: C5/8{trill} r/8 r/2.\n")), [(0, 60, 72, 80), (60, 120, 74, 80), (120, 216, 72, 80)])
        self.assertEqual(notes(song("  bar C\n    P: C5/16{trill} r/16 r/8 r/2.\n")), [(0, 108, 72, 80)])       # 108 // 60 = 1
        self.assertEqual(notes(song("  bar C\n    P: C5/#200{trill d=179} r/#1720\n")), [(0, 179, 72, 80)])     # 2 -> 1 note

    def test_interval_articulation_tie_and_transposition(self):
        got = notes(song("  bar C\n    P: C5/4~{trill=-1 a=leg v=50}\n       C5/4 r/2\n", tail="play s transpose=+2\n"))
        # tied: 960 ticks, legato; 16 -> 15 notes
        self.assertEqual(len(got), 15)
        self.assertEqual(got[0], (0, 60, 74, 50))
        self.assertEqual(got[1], (60, 120, 73, 50))
        self.assertEqual(got[-1], (840, 960, 74, 50))

    def test_drum_roll(self):
        got = notes(song("  bar C\n    K: snare/4{trill} r/2.\n", head=HK), "K")      # 432 // 60 = 7
        self.assertEqual(got, [(60 * j, 60 * j + 60, 38, 80) for j in range(6)] + [(360, 432, 38, 80)])

    def test_errors(self):
        for bad in ("[C4 E4]/1{trill}", "C4/1{trill=0}", "C4/1{trill=13}", "C4/1{trill=-13}", "C4/1{trill=x}", "C4/1{trill=}"):
            self.assertEqual(errs(song("  bar C\n    P: %s\n" % bad)), [("E001", 7)], bad)
        self.assertEqual(errs(song("  bar C\n    K: snare/1{trill=2}\n", head=HK)), [("E001", 8)])
        self.assertEqual(errs(song("  bar C\n    P: G9/1{trill}\n")), [("E006", 7)])
        self.assertEqual(errs(song("  bar C\n    P: F9/1{trill}\n")), [])
        self.assertEqual(errs(song("  bar C\n    P: F9/1{trill}\n", tail="play s transpose=+1\n")), [("E006", 7)])


class Grace(unittest.TestCase):
    def test_default_and_custom_length(self):
        self.assertEqual(notes(song("  bar C\n    P: r/4 C5/4{grace=B4} r/2\n")), [(420, 480, 71, 80), (480, 912, 72, 80)])
        self.assertEqual(notes(song("  bar C\n    P: r/4 C5/4{grace=B4/8 v=33} r/2\n")), [(240, 480, 71, 33), (480, 912, 72, 33)])
        self.assertEqual(notes(song("  bar C\n    P: r/4 C5/4{grace=m10/#7} r/2\n"))[0], (473, 480, 10, 80))

    def test_start_of_the_song(self):
        self.assertEqual(notes(song("  bar C\n    P: C5/1{grace=B4}\n")), [(0, 1728, 72, 80)])                 # left out at tick 0
        self.assertEqual(notes(song("  bar C\n    P: r/#30 C5/#1890{grace=B4}\n"))[0], (0, 30, 71, 80))         # shortened

    def test_follows_offset_and_transposition(self):
        got = notes(song("  bar C\n    P: r/4 C5/4{grace=B4 o=-20} r/2\n", tail="play s transpose=-12\n"))
        self.assertEqual(got, [(400, 460, 59, 80), (460, 892, 60, 80)])

    def test_cuts_the_same_pitch_before_it(self):
        got = notes(song("  bar C\n    P: B4/4{a=leg} C5/4{grace=B4} r/2\n"))
        self.assertEqual(got, [(0, 420, 71, 80), (420, 480, 71, 80), (480, 912, 72, 80)])

    def test_drums_and_chords(self):
        self.assertEqual(notes(song("  bar C\n    K: r/4 snare/4{grace=snare/#20} r/2\n", head=HK), "K"),
                         [(460, 480, 38, 80), (480, 912, 38, 80)])
        got = notes(song("  bar C\n    P: r/4 [C4 E4]/4{grace=B3} r/2\n"))
        self.assertEqual(got, [(420, 480, 59, 80), (480, 912, 60, 80), (480, 912, 64, 80)])

    def test_errors(self):
        for bad in ("C4/1{grace=}", "C4/1{grace}", "C4/1{grace=H4}", "C4/1{grace=kick}", "[C4{grace=B3} E4]/1"):
            self.assertEqual(errs(song("  bar C\n    P: %s\n" % bad)), [("E001", 7)], bad)
        self.assertEqual(errs(song("  bar C\n    P: C4/1{grace=B3/5}\n")), [("E007", 7)])
        self.assertEqual(errs(song("  bar C\n    P{grace=B3}: C4/1\n")), [("E001", 7)])
        self.assertEqual(errs(H + "pattern p base=3 dur=/4 : 1{grace=B3}\n"), [("E001", 5)])


class Arp(unittest.TestCase):
    def test_up_down_and_custom(self):
        self.assertEqual(notes(song("  bar C\n    P: [G4 C4 E4]/2{arp} r/2\n")), [(0, 864, 60, 80), (30, 864, 64, 80), (60, 864, 67, 80)])
        self.assertEqual(notes(song("  bar C\n    P: [C4 E4 G4]/2{arp=-100} r/2\n")), [(0, 864, 67, 80), (100, 864, 64, 80), (200, 864, 60, 80)])

    def test_never_past_the_end(self):
        got = notes(song("  bar C\n    P: [C4 E4 G4]/#50{arp=40 a=leg} r/#1870\n"))
        self.assertEqual(got, [(0, 50, 60, 80), (40, 50, 64, 80), (49, 50, 67, 80)])

    def test_with_grace_and_numbering(self):
        text = song("  bar C\n    P: r/4 [C4 E4]/4{arp=-10 grace=B3} r/2\n")
        self.assertEqual(notes(text), [(420, 480, 59, 80), (480, 912, 64, 80), (490, 912, 60, 80)])
        compiled, _ = compile_text(text)
        self.assertEqual([(e.pitch, e.seq) for e in compiled.events if e.kind == "note_on"], [(59, 0), (64, 2), (60, 4)])

    def test_voicing(self):
        head = H + "voicing w base=3 : 1 5 10\n"
        self.assertEqual(notes(song("  bar C\n    P: *w/1{arp=20}\n", head=head)), [(0, 1728, 48, 80), (20, 1728, 55, 80), (40, 1728, 64, 80)])

    def test_errors(self):
        for bad in ("C4/1{arp}", "[C4 E4]/1{arp=0}", "[C4 E4]/1{arp=481}", "[C4 E4]/1{arp=1.5}", "[C4 E4]/1{arp trill}"):
            self.assertEqual(errs(song("  bar C\n    P: %s\n" % bad)), [("E001", 7)], bad)


class Program(unittest.TestCase):
    def test_track_bytes_by_hand(self):
        text = "loma 1.2\ntempo 120\nmeter 4/4\ntrack P ch=2 program=7\nsection s\n  bar C\n    P: C4/2 program=9 C4/2\nend\nplay s\n"
        track = bytes.fromhex(
            "00FF030150"        # name "P"
            "00C107"            # program 7 on channel 2
            "00913C50"          # tick 0: C4, velocity 80
            "8660813C40"        # delta 864 (90% of 960): note off
            "60C109"            # delta 96, tick 960: program 9, before the note that starts there
            "00913C50"
            "8660813C40"        # tick 1824
            "60FF2F00")         # delta 96: end of track at 1920
        midi = compile_text(text)[1]
        self.assertTrue(midi.endswith(b"MTrk" + len(track).to_bytes(4, "big") + track))

    def test_events_and_at(self):
        text = song("  bar C\n    P: program=5 C4/1\n    K: kick/2 program=16 kick/2\n", head=HK) + "at 7 P program=127\n"
        compiled, _ = compile_text(text)
        got = [(e.tick, e.ch, e.data["program"]) for e in compiled.events if e.kind == "program"]
        self.assertEqual(got, [(0, 1, 5), (7, 1, 127), (960, 10, 16)])

    def test_decompile_round_trip(self):
        text = song("  bar C\n    P: C4/2 program=40 E4/2\n    K: program=8 kick/1\n", head=HK) + "at 0 P program=3\n"
        midi = compile_text(text)[1]
        source, warnings = decompile(midi)
        self.assertEqual(warnings, [])
        self.assertTrue(source.startswith("loma 1.2\n"))
        self.assertIn("track P ch=1 program=0\n", source)
        self.assertIn("at 0 P program=3\n", source)
        self.assertIn("at 0 K program=8\n", source)
        self.assertEqual(compile_text(source)[1], midi)

    def test_errors(self):
        for bad in ("program=128", "program=x", "program=", "program=5>9/4", "program=-1"):
            self.assertEqual(errs(song("  bar C\n    P: %s C4/1\n" % bad)), [("E001", 7)], bad)
            self.assertEqual(errs(song("  bar C\n    P: C4/1\n") + "at 0 P %s\n" % bad), [("E001", 10)], bad)


class Percussion(unittest.TestCase):
    def test_the_map_is_complete(self):
        self.assertEqual(sorted(list(DRUMS.values()) + list(DRUMS_12.values())), list(range(35, 82)))
        self.assertFalse(set(DRUMS) & set(DRUMS_12))

    def test_names(self):
        got = notes(song("  bar C\n    K: clap/4 cowbell/4 ftom/4 triangle/4\n", head=HK), "K")
        self.assertEqual([n[2] for n in got], [39, 56, 43, 81])
        self.assertEqual(errs(song("  bar C\n    P: clap/1\n", head=HK)), [("E001", 8)])
        try:
            compile_text(song("  bar C\n    K: clapp/1\n", head=HK))
        except LomaErrors as e:
            self.assertEqual(e.errors[0].ctx.get("did_you_mean"), "clap")


class SectionFrom(unittest.TestCase):
    BASE = "section a\n  bar C\n    P: C4/1\n    Q: C2/1\n  repeat 2\n    bar F\n      P: F4/1\n      Q: F2/1\n  end\n  bar G\n    P: G4/1\n    Q: G2/1\nend\n"
    HQ = H + "track Q ch=2 program=32\n"            # lines 1-5; BASE is lines 6-18

    def test_whole_bar_and_single_tracks(self):
        text = self.HQ + self.BASE + "section b from a\n  bar 3 Am tempo=90\n    P: A4/2 r/2\n  bar 2\n    Q: A2/2 B2/2\nend\nplay b\n"
        self.assertEqual(notes(text), [(0, 1728, 60, 80), (1920, 3648, 65, 80), (3840, 5568, 65, 80), (5760, 6624, 69, 80)])
        # bar 2 keeps its P line and gets a new Q line, in both passes of the repeat; bar 3 lost its Q line
        self.assertEqual(notes(text, "Q"), [(0, 1728, 36, 80), (1920, 2784, 45, 80), (2880, 3744, 47, 80),
                                            (3840, 4704, 45, 80), (4800, 5664, 47, 80)])
        compiled, _ = compile_text(text)
        self.assertEqual([(e.tick, e.data["bpm"]) for e in compiled.events if e.kind == "tempo"], [(0, 120), (5760, 90)])
        self.assertEqual(compile_text(self.HQ + self.BASE + "play a\n")[0].end_tick, 7680)      # the base is untouched

    def test_from_a_section_from(self):
        text = self.HQ + self.BASE + "section b from a\n  bar 1 Dm\n    P: D4/1\nend\nsection c from b\n  bar 3 Dm\n    P: D5/1\nend\nplay c\n"
        self.assertEqual([n[2] for n in notes(text)], [62, 65, 65, 74])

    def test_meter_is_worked_out_again(self):
        base = "section a\n  bar C meter=3/4\n    P: C4/2.\n  bar C\n    P: C4/2.\nend\n"
        keep = H + base + "section b from a\n  bar 1 F meter=3/4\n    P: F4/2.\nend\nplay b\n"
        self.assertEqual(compile_text(keep)[0].bars, [0, 1440])
        lose = H + base + "section b from a\n  bar 1 F\n    P: F4/1\nend\nplay b\n"
        self.assertEqual(errs(lose), [("E003", 9)])                 # bar 2 of the base is now a 4/4 bar
        change = H + base + "section b from a\n  bar 2 C meter=2/4\n    P: C4/2\nend\nplay a\nplay b\n"
        compiled, _ = compile_text(change)
        self.assertEqual(compiled.bars, [0, 1440, 2880, 4320])
        self.assertEqual([(e.tick, e.data["num"]) for e in compiled.events if e.kind == "meter"], [(4320, 2)])

    def test_errors(self):
        base = self.HQ + self.BASE                                  # 18 lines
        for body, want in (("section b from zz\n  bar 1 Zz\nend\n", [("E004", 19)]),
                           ("section b from a\n  bar 4 C\n    P: C4/1\nend\n", [("E004", 20)]),
                           ("section b from a\n  bar 0 C\nend\n", [("E004", 20)]),
                           ("section b from a\n  bar C\n    P: C4/1\nend\n", [("E001", 20)]),
                           ("section b from a\n  bar 1 C\n    P: C4/1\n  bar 1 F\n    P: F4/1\nend\n", [("E001", 22)]),
                           ("section b from a\n  repeat 2\n    bar 1 C\n      P: C4/1\n  end\nend\n", [("E001", 20)]),
                           ("section b from a\n  bar 2 tempo=60\nend\n", [("E001", 20)]),
                           ("section a from a\n  bar 1 Zz\nend\n", [("E019", 19)]),
                           ("section b from a x\n  bar 1 Zz\nend\n", [("E001", 19)]),
                           ("section b from b\nend\n", [("E004", 19)]),
                           ("section b from a\n  bar 1 C\n    P: C4/2\nend\n", [("E003", 21)]),
                           ("section b from a\n  bar 3\n    Q: G2/2\nend\n", [("E003", 21)])):
            self.assertEqual(errs(base + body + "play a\n"), want, body)

    def test_wrong_first_line_hides_its_body_and_its_uses(self):
        text = self.HQ + self.BASE + "section b from zz\n  bar 1 Zz\n    P: H4/1\nend\nsection c from b\n  bar 9 C\nend\nplay b\nplay c\n"
        self.assertEqual(errs(text), [("E004", 19)])


class Versions(unittest.TestCase):
    def test_new_constructs_need_1_2(self):
        old = HK.replace("loma 1.2", "loma 1.1")
        for content, line in (("P: C4/1{trill}", 8), ("P: C4/1{grace=B3}", 8), ("P: [C4 E4]/1{arp}", 8), ("P: program=3 C4/1", 8), ("K: clap/1", 8)):
            self.assertEqual(errs(song("  bar C\n    %s\n" % content, head=old)), [("E020", line)], content)
        self.assertEqual(errs(song("  bar C\n    P: C4/1\n", head=old) + "at 0 P program=3\n"), [("E020", 11)])
        self.assertEqual(errs(song("  bar C\n    P: C4/1\n", head=old) + "section t from s\n  bar 1 Zz\nend\n"), [("E020", 11)])

    def test_older_files_give_the_same_bytes_when_they_declare_1_2(self):
        paths = [p for p in sorted(glob.glob(os.path.join(ROOT, "conformance", "valid", "*.loma")))
                 if os.path.basename(p)[0] in "02345"]
        self.assertGreaterEqual(len(paths), 100)
        for path in paths:
            with open(path, "rb") as f:
                lines = f.read().split(b"\n")
            index = next(i for i, ln in enumerate(lines) if ln.lstrip(b"\xef\xbb\xbf \t").startswith(b"loma "))
            version = lines[index].split(b"#")[0].split()[1]
            lines[index] = lines[index].replace(version, b"1.2", 1)
            with open(path[:-5] + ".mid", "rb") as f:
                self.assertEqual(compile_text(b"\n".join(lines).decode("utf-8"))[1], f.read(), os.path.basename(path))


if __name__ == "__main__":
    unittest.main()
