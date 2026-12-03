#!/usr/bin/env python3
"""Entry point for "The World in One Picture - Thursday 3 December 2026"
(make.fun bounty news-image-20261203).

Standard library only. Copies the bundled entry.png to
$OUTPUT_DIR/entry.png (default /output), creating the output
directory if needed, and verifies the copy byte-for-byte
(SHA-256) and that it is at most 1 MiB.
"""

import hashlib
import os
import shutil
import sys

MAX_BYTES = 1 * 1024 * 1024


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print("error: bundled entry.png not found next to main.py", file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    dest = os.path.join(output_dir, "entry.png")

    source_hash = sha256_of(source)
    source_size = os.path.getsize(source)
    if source_size > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB limit" % source_size,
              file=sys.stderr)
        return 1

    shutil.copyfile(source, dest)

    copy_hash = sha256_of(dest)
    if copy_hash != source_hash:
        print("error: sha256 mismatch after copy", file=sys.stderr)
        return 1
    if os.path.getsize(dest) != source_size:
        print("error: size mismatch after copy", file=sys.stderr)
        return 1

    print("entry.png sha256 %s (%d bytes) -> %s" % (copy_hash, source_size, dest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
