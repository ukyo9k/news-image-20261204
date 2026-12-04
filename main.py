#!/usr/bin/env python3
"""Entry point for the news-image-20261204 poster.

Writes the 1024x1024 poster to /output/entry.png (or to the directory
named by MAKEFUN_OUTPUT_DIR). The image is regenerated from
draw_poster.py when Pillow is available; otherwise the committed
entry.png is copied byte for byte. Both paths are deterministic:
running this program twice writes identical bytes.
"""

import os
import shutil
import sys


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def main():
    dest = output_path()
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        sys.path.insert(0, here)
        import draw_poster

        img = draw_poster.build_poster()
        img.save(dest, format="PNG", optimize=True)
    except ImportError:
        # No Pillow in this environment: ship the committed image.
        src = os.path.join(here, "entry.png")
        if not os.path.isfile(src):
            raise FileNotFoundError(src)
        shutil.copyfile(src, dest)


if __name__ == "__main__":
    main()
