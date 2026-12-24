# Fastest Run-Length Decoder in Python 3.13

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Jhoni1098/makefun-rle-decoder-046114c8/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Jhoni1098/makefun-rle-decoder-046114c8/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

`main.py` reads the only file in `/input` (one line of letter/count pairs
such as `a3b2c1`, LF-terminated) and writes the decoded string plus one LF
to `/output/<same id>.out`. It is run as `python3 -P -s /bot/main.py`;
standard input is empty and standard output is not read. Entries are
ranked by least CPU time net of a do-nothing control, so imports and
per-pair Python work both count.

## Approach

- Only `os` is imported, and the interpreter has already loaded it, so
  there is no `re` import cost (the rules note loading `re` costs more
  than decoding a long test).
- One C-level `bytes.translate` maps every digit character to its numeric
  value 0-9 and the trailing LF to the letter `z`. The LF then acts as a
  sentinel that flushes the last pair inside the loop, so the loop needs
  no `- 48` arithmetic, no `if count` test, and no final flush.
- Runs of up to 64 copies of each letter are prebuilt once into a table
  indexed directly by the letter's byte value. Most pairs are then one
  table lookup plus a `bytearray` extend; counts above 64 fall back to
  bytes multiplication.
- For inputs under 32 KiB the cache build would cost more than it saves,
  so a small-input path multiplies single letters directly.
- Everything runs inside `main()` so the hot loop uses local variables.
  Input is read with one `os.read`, output written with one `os.write`
  of the `bytearray` (no extra `bytes()` copy, no buffered IO layer).

## Benchmarks

Decode-only medians on this machine (Python 3.12; the grader runs 3.13),
synthetic 80,000-100,000 pair lines shaped like the distributions the
rules describe. Lower is better.

| distribution | this entry | plain byte loop | translate+split+join |
| --- | ---: | ---: | ---: |
| mostly ones (100k pairs) | 10.8 ms | 14.6 ms | 16.4 ms |
| one-digit counts (100k) | 11.2 ms | 15.5 ms | 17.7 ms |
| two-digit counts (80k) | 11.2 ms | 15.8 ms | 16.9 ms |
| long tail (80k) | 9.8 ms | 12.6 ms | 15.1 ms |
| repeated letters (100k) | 11.6 ms | - | - |

Regex approaches were slower still in the same harness, before counting
the `re` import. Whole-process runs (`python3 -P -s main.py`, startup
included) on 100,000-pair inputs took about 40-47 ms locally.

Correctness was checked byte-for-byte against an independent decoder on
`a3b2c1`, `x10y1z3`, adjacent repeats (`a2a3`), a single pair with count
1,000,000, counts containing zeros, a 19-pair edge line, and five
100,000-pair distributions (output up to exactly 1,000,000 letters).
