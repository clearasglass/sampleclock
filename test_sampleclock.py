import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction

from sampleclock import main, spans


class SampleClockTests(unittest.TestCase):
    def test_fractional_rate(self):
        with redirect_stdout(io.StringIO()) as output:
            main(["30000/1001", "3"])
        self.assertEqual(output.getvalue().splitlines(), [
            "frame,start_sample,end_sample,samples",
            "0,0,1602,1602", "1,1602,3203,1601", "2,3203,4805,1602",
        ])

    def test_no_drift_in_1001_seconds(self):
        rows = spans(Fraction(30000, 1001), 30000, rate=44100)
        self.assertEqual(sum(row[3] for row in rows), 44100 * 1001)

    def test_chunk_agrees_with_full_timeline(self):
        fps = Fraction(24000, 1001)
        full = list(spans(fps, 123, rate=44100))
        self.assertEqual(list(spans(fps, 3, rate=44100, start=120)), full[-3:])

    def test_half_sample_rounds_up(self):
        with redirect_stdout(io.StringIO()) as output:
            main(["24", "1", "--rate", "44100", "--start", "1", "--json"])
        self.assertEqual(json.loads(output.getvalue()), [
            {"frame": 1, "start_sample": 1838, "end_sample": 3675, "samples": 1837}
        ])

    def test_bad_arguments_produce_no_table(self):
        for args in (["0", "1"], ["1/0", "1"], ["24", "0"],
                     ["24", "1", "--start", "-1"], ["24", "1", "--rate", "0"]):
            with (
                self.subTest(args=args),
                redirect_stderr(io.StringIO()),
                redirect_stdout(io.StringIO()) as output,
                self.assertRaises(SystemExit) as err,
            ):
                main(args)
            self.assertEqual(err.exception.code, 2)
            self.assertEqual(output.getvalue(), "")
