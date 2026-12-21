"""Unpacks data/dimacs/*.gr.gz next to the archives (the experiments read the .gr files)."""
import glob
import gzip
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for src in sorted(glob.glob(os.path.join(ROOT, "data", "dimacs", "*.gr.gz"))):
    dst = src[:-3]
    if not os.path.exists(dst):
        with gzip.open(src, "rb") as a, open(dst, "wb") as b:
            shutil.copyfileobj(a, b)
    print(os.path.basename(dst), os.path.getsize(dst), "bytes")
