"""Unpacks data/dimacs/*.gr.gz and data/snap/*.txt.gz next to the archives (the experiments read the unpacked files)."""
import glob
import gzip
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for src in sorted(glob.glob(os.path.join(ROOT, "data", "dimacs", "*.gr.gz")) + glob.glob(os.path.join(ROOT, "data", "snap", "*.txt.gz"))):
    dst = src[:-3]
    if not os.path.exists(dst):
        with gzip.open(src, "rb") as a, open(dst, "wb") as b:
            shutil.copyfileobj(a, b)
    print(os.path.basename(dst), os.path.getsize(dst), "bytes")
