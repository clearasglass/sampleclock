# sampleclock

Map video frames to contiguous audio sample ranges. Use the CSV to split a recording at frame boundaries or the JSON to drive an edit script.

Requires Python 3.10+ and the standard library.

```sh
python sampleclock.py 30000/1001 3
```

```csv
frame,start_sample,end_sample,samples
0,0,1602,1602
1,1602,3203,1601
2,3203,4805,1602
```

Frame and sample indices start at zero. Each row describes the slice `audio[start_sample:end_sample]`, with the end excluded. A sample index refers to the same instant across all channels. The default sample rate is 48,000 Hz.

For two frames starting at frame 120 with 44.1 kHz audio, run

```sh
python sampleclock.py 24000/1001 2 --rate 44100 --start 120 --json
```

## Why lengths alternate

At 30,000/1,001 fps, each frame spans 1,601.6 samples at 48 kHz. Rounding each frame to 1,602 would add 12,000 samples over 30,000 frames. Instead each boundary is computed from its absolute frame index using integer arithmetic. Exactly half a sample rounds up. Generating a later chunk separately gives the same cuts.

Enter the exact rate for your source. The decimal `29.97` means `2997/100`, which differs slightly from `30000/1001`. The tool assumes a constant frame rate.

Run tests with `python -B -m unittest discover`.
