#!/usr/bin/env python3
"""Compress an image into:
  1) 1600px EXIF-stripped WebP in blog-media/<subdir>/<slug>.webp (pushed to GitHub)
  2) 480px (~20 KB) same-origin WebP thumbnail in ../Blog/source/<subdir>/thumbs/<slug>.webp

Usage:
  python3 upload.py <footprints|photos> <slug> <input_image> [caption]
Example:
  python3 upload.py footprints chengdu-01 ~/Downloads/IMG_001.jpg "春熙路傍晚"
"""

import os
import subprocess
import sys
from PIL import Image, ImageOps


def save_resized_webp(im, dst_path, max_side, quality):
    lanczos = getattr(Image, "Resampling", Image).LANCZOS
    w, h = im.size
    out = im
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        out = im.resize((round(w * scale), round(h * scale)), lanczos)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    out.save(dst_path, "WEBP", quality=quality, method=6)
    return out.size, os.path.getsize(dst_path) / 1024.0


def main():
    if len(sys.argv) < 4:
        print("Usage: python3 upload.py <footprints|photos> <slug> <input_image> [caption]")
        sys.exit(1)

    subdir = sys.argv[1].strip("/")
    slug = sys.argv[2].removesuffix(".webp")
    src_path = os.path.expanduser(sys.argv[3])
    caption = sys.argv[4] if len(sys.argv) > 4 else ""

    repo_root = os.path.dirname(os.path.abspath(__file__))
    dst_rel = f"{subdir}/{slug}.webp"
    dst_full = os.path.join(repo_root, dst_rel)

    im = Image.open(src_path)
    im = ImageOps.exif_transpose(im).convert("RGB")

    full_size, full_kb = save_resized_webp(im, dst_full, max_side=1600, quality=82)
    print(f"Full  -> {dst_rel} ({full_size[0]}x{full_size[1]}, {full_kb:.1f} KB, EXIF stripped)")

    # Also generate lightweight ~20 KB same-origin thumbnail in sibling Blog repo if present
    blog_thumb = os.path.abspath(os.path.join(repo_root, "..", "Blog", "source", subdir, "thumbs", f"{slug}.webp"))
    if os.path.isdir(os.path.abspath(os.path.join(repo_root, "..", "Blog", "source"))):
        t_size, t_kb = save_resized_webp(im, blog_thumb, max_side=480, quality=76)
        print(f"Thumb -> {blog_thumb} ({t_size[0]}x{t_size[1]}, {t_kb:.1f} KB)")

    subprocess.run(["git", "-C", repo_root, "add", dst_rel], check=True)
    subprocess.run(["git", "-C", repo_root, "commit", "-m", f"Add {dst_rel}"], check=True)
    subprocess.run(["git", "-C", repo_root, "push", "origin", "main"], check=True)

    print("\nPaste into source/_data/footprints.yml:")
    print(f'      - src: "{dst_rel}"')
    if caption:
        print(f'        caption: "{caption}"')


if __name__ == "__main__":
    main()
