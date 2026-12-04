#!/usr/bin/env python3
"""Entry point for the news-image-20261203 competition.

Copies the pre-rendered poster (entry.png, drawn by draw_poster.py) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output), creating the directory
if needed, then verifies the copy is byte-for-byte the same size as the
source. Standard library only, no network, no randomness, no clock:
both runs write identical bytes.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print("error: %s not found" % src, file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    src_size = os.path.getsize(src)
    dst_size = os.path.getsize(dst)
    if src_size != dst_size:
        print(
            "error: copied size %d != source size %d" % (dst_size, src_size),
            file=sys.stderr,
        )
        return 1
    # Size alone cannot catch a corrupted copy, so compare hashes too.
    if sha256_of(src) != sha256_of(dst):
        print("error: copied file hash differs from source", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (dst, dst_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
