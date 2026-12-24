# Fastest run-length decoder for make.fun.
#
# The grader runs this as `python3 -P -s /bot/main.py`. The single input
# file in /input holds one line of letter/count pairs (a3b2c1) ending in
# LF; the decoded string plus one LF goes to /output/<same id>.out.
# Standard input is empty and standard output is not read.
#
# Method (benchmarked against regex, split/translate+join, str and plain
# byte loops; see README): one C-level bytes.translate turns every digit
# character into its numeric value 0-9 and the trailing LF into the
# letter 'z', which then acts as a sentinel that flushes the last pair.
# The Python loop therefore never subtracts 48 and never needs a final
# flush or an "if count" test. Runs of up to 64 copies of each letter
# are prebuilt once, so most pairs are a table lookup plus a bytearray
# extend; larger counts fall back to bytes multiplication. Everything
# runs inside main() so the hot loop uses local variables, and the only
# import is os, which the interpreter has already loaded.
import os


def main():
    name = os.listdir("/input")[0]
    fd = os.open("/input/" + name, os.O_RDONLY)
    data = os.read(fd, 1048576)
    if len(data) == 1048576:  # cannot happen under the stated bounds
        chunks = [data]
        while True:
            chunk = os.read(fd, 1048576)
            if not chunk:
                break
            chunks.append(chunk)
        data = b"".join(chunks)

    # Digit characters become values 0-9; the final LF becomes 'z', a
    # sentinel letter that flushes the last run inside the loop.
    table = bytes.maketrans(b"0123456789\n", bytes(range(10)) + b"z")
    singles = (b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
               b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
               b"u", b"v", b"w", b"x", b"y", b"z")
    out = bytearray()
    letter = 97  # 'a'; its run length starts at 0, so it emits nothing
    count = 0
    if len(data) < 32768:
        # Small input: building the run cache would cost more CPU than
        # it saves, so multiply the single letter directly.
        single = (b"",) * 97 + singles
        for b in data.translate(table):
            if b >= 97:  # a letter: flush the previous run
                out += single[letter] * count
                letter = b
                count = 0
            else:  # a digit value 0-9
                count = count * 10 + b
    else:
        # runs[letter][count] for count <= 64, indexed directly by the
        # letter's byte value (the 97 leading Nones are never touched).
        runs = (None,) * 97 + tuple([s * c for c in range(65)] for s in singles)
        for b in data.translate(table):
            if b >= 97:  # a letter: flush the previous run, start a new one
                out += runs[letter][count] if count < 65 else runs[letter][1] * count
                letter = b
                count = 0
            else:  # a digit value 0-9
                count = count * 10 + b
    out.append(10)  # exactly one trailing LF

    try:
        fd = os.open("/output/" + name[:-2] + "out",
                     os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    except FileNotFoundError:  # the grader provides /output; be safe anyway
        os.mkdir("/output")
        fd = os.open("/output/" + name[:-2] + "out",
                     os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    written = os.write(fd, out)
    if written < len(out):  # short write; finish the rest
        view = memoryview(out)
        while written < len(out):
            written += os.write(fd, view[written:])


main()
