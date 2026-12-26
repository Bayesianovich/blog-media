#!/usr/bin/env python3
"""Compress one or more images to EXIF-stripped WebP and place them into blog-media.

Usage:
  python3 upload.py <subdir: footprints|photos> <output-slug> <input-image> [caption]
Example:
  python3 upload.py footprints chengdu-01 ~/Downloads/IMG_001.jpg "春熙路傍晚"
"""

import os
import subprocess
import sys
from PIL import Image, ImageOps


def main():
    if len(sys.argv) < 4:
        print("Usage: python3 upload.py <footprints|photos> <slug> <input_image> [caption]")
        sys.exit(1)

    subdir = sys.argv[1].strip("/")
    slug = sys.argv[2].removesuffix(".webp")
    src_path = os.path.expanduser(sys.argv[3])
    caption = sys.argv[4] if len(sys.argv) > 4 else ""

    repo_root = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(repo_root, subdir)
    os.makedirs(out_dir, exist_ok=True)
    dst_rel = f"{subdir}/{slug}.webp"
    dst_path = os.path.join(repo_root, dst_rel)

    lanczos = getattr(Image, "Resampling", Image).LANCZOS
    im = Image.open(src_path)
    im = ImageOps.exif_transpose(im).convert("RGB")
    max_side = 1600
    w, h = im.size
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        im = im.resize((round(w * scale), round(h * scale)), lanczos)
    im.save(dst_path, "WEBP", quality=82, method=6)
    kb = os.path.getsize(dst_path) / 1024.0
    print(f"Saved {dst_rel} ({im.size[0]}x{im.size[1]}, {kb:.1f} KB, EXIF stripped)")

    subprocess.run(["git", "-C", repo_root, "add", dst_rel], check=True)
    subprocess.run(["git", "-C", repo_root, "commit", "-m", f"Add {dst_rel}"], check=True)
    subprocess.run(["git", "-C", repo_root, "push", "origin", "main"], check=True)

    print("\nPaste into source/_data/footprints.yml:")
    print(f'      - src: "{dst_rel}"')
    if caption:
        print(f'        caption: "{caption}"')


if __name__ == "__main__":
    main()
