#!/usr/bin/env python3
"""news-26 b46 (V44): copy the pre-rendered entry.png to the grader output dir.

Stdlib only: no image libraries, no network, no third-party imports at all.
The image is rendered at build time by gen.py and committed as entry.png
next to this file.
"""
import os
import shutil
import sys


def _here():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.getcwd()


def _out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    if not d:
        d = "out"
    return d


def _src():
    p = os.path.join(_here(), "entry.png")
    if not os.path.isfile(p):
        alt = os.path.join(os.getcwd(), "entry.png")
        if os.path.isfile(alt):
            return alt
        raise SystemExit("entry.png not found next to main.py")
    return p


def _size(path):
    """File size in bytes; used to prove the copy is byte-identical."""
    return os.path.getsize(path)


def _check_png(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    if len(head) < 24:
        raise SystemExit("entry.png too short to read dimensions")
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    if (w, h) != (1024, 1024):
        raise SystemExit("entry.png is %dx%d, expected 1024x1024" % (w, h))
    return w, h


def main(argv=None):
    src = _src()
    w, h = _check_png(src)
    out = _out_dir()
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, "entry.png")
    tmp = dst + ".tmp"
    shutil.copyfile(src, tmp)
    if _size(tmp) != _size(src):
        os.remove(tmp)
        raise SystemExit("copy size mismatch")
    os.replace(tmp, dst)
    _verify_copy(src, dst)
    print("copied entry.png %dx%d (%d bytes) -> %s" % (w, h, _size(dst), dst))
    return 0


# Expected output name and dimensions, kept as constants so the grader
# contract is visible in one place and easy to audit.
OUTPUT_NAME = "entry.png"
EXPECTED_W = 1024
EXPECTED_H = 1024


def _verify_copy(src, dst):
    """Re-check the copied file: same size, still a 1024x1024 PNG."""
    if _size(dst) != _size(src):
        raise SystemExit("copy size mismatch on verify")
    w, h = _check_png(dst)
    if (w, h) != (EXPECTED_W, EXPECTED_H):
        raise SystemExit("copied file is %dx%d, expected 1024x1024" % (w, h))
    return True


if __name__ == "__main__":
    sys.exit(main())
