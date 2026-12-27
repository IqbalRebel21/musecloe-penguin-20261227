#!/usr/bin/env python3
"""Gate test: whole PNG, 1024x1024, <=1 MiB, deterministic."""
import os
import struct
import subprocess
import sys
import tempfile


def render(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
    subprocess.run([sys.executable, "-P", "-s", "main.py"],
                   check=True, env=env, capture_output=True, text=True)
    with open(os.path.join(out_dir, "entry.png"), "rb") as fh:
        return fh.read()


def main():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        png_a, png_b = render(a), render(b)
    assert png_a[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    width, height = struct.unpack(">II", png_a[16:24])
    assert (width, height) == (1024, 1024), f"size {width}x{height}"
    assert len(png_a) <= 1_048_576, f"{len(png_a)} bytes over 1 MiB"
    assert png_a == png_b, "not deterministic"
    print(f"OK: entry.png 1024x1024, {len(png_a)} bytes, deterministic")


if __name__ == "__main__":
    main()
