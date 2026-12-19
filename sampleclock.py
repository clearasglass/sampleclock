"""Print sample-accurate audio ranges for consecutive video frames."""

import argparse
import csv
from fractions import Fraction
from itertools import pairwise
import json
import sys


def spans(fps: Fraction, frames: int, *, rate: int = 48000, start: int = 0):
    """Yield (frame, first sample, exclusive end, length) on a zero-based timeline."""
    if fps <= 0 or rate <= 0 or frames <= 0 or start < 0:
        raise ValueError("fps, rate and frames must be positive and start must be >= 0")

    numerator = rate * fps.denominator
    denominator = fps.numerator

    def boundary(frame):
        # Round each absolute timestamp to the nearest sample, with ties up.
        return (frame * numerator + denominator // 2) // denominator

    cuts = map(boundary, range(start, start + frames + 1))
    return (
        (frame, left, right, right - left)
        for frame, (left, right) in enumerate(pairwise(cuts), start)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fps", help="exact frame rate, e.g. 25 or 30000/1001")
    parser.add_argument("frames", type=int, help="number of frames to map")
    parser.add_argument("--rate", type=int, default=48000, help="sample rate in Hz (48000)")
    parser.add_argument("--start", type=int, default=0, help="first frame index (0)")
    parser.add_argument("--json", action="store_true", help="emit a JSON array")
    args = parser.parse_args(argv)

    try:
        fps = Fraction(args.fps)
    except (ValueError, ZeroDivisionError):
        parser.error("fps must be a number or fraction with a nonzero denominator")

    columns = ("frame", "start_sample", "end_sample", "samples")
    try:
        rows = spans(fps, args.frames, rate=args.rate, start=args.start)
    except ValueError as error:
        parser.error(str(error))

    if args.json:
        items = [dict(zip(columns, row)) for row in rows]
        print(json.dumps(items, indent=2))
    else:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
