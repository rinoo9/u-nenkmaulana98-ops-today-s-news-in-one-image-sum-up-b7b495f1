#!/usr/bin/env python3
"""Entry program for u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.

Copies the pre-built front-page image (entry.png, composed in this
repository by compose.py from the day's verified press illustrations)
to /output/entry.png. Standard library only, no network, deterministic:
a byte copy, so both runs write identical bytes. The sha256 printed at
the end proves the copy matches the source byte for byte.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
EXPECTED = (1024, 1024)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return (w, h)


def validate(src):
    """Refuse anything over the size limit or not 1024x1024.

    Returns (size, dims) for a good source, exits otherwise.
    """
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB limit" % size,
              file=sys.stderr)
        sys.exit(1)
    dims = png_size(src)
    if dims != EXPECTED:
        print("entry.png is %s, expected 1024x1024" % (dims,),
              file=sys.stderr)
        sys.exit(1)
    return size, dims


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out = os.path.join("/output", "entry.png")
    os.makedirs("/output", exist_ok=True)
    size, dims = validate(src)
    print("source sha256 %s" % sha256_file(src))
    shutil.copyfile(src, out)
    if sha256_file(src) != sha256_file(out):
        print("copy mismatch: /output/entry.png differs from entry.png",
              file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, dims[0], dims[1]))
    print("sha256 %s" % sha256_file(out))


if __name__ == "__main__":
    main()
