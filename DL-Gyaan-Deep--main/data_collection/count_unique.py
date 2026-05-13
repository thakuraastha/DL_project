"""Count unique vs duplicate images using MD5 hash"""
import hashlib
from pathlib import Path
from collections import defaultdict

def count_unique(folder):
    hashes = {}
    duplicates = 0
    total = 0
    for f in Path(folder).rglob("*.jpg"):
        total += 1
        try:
            h = hashlib.md5(open(f,"rb").read()).hexdigest()
            if h in hashes:
                duplicates += 1
            else:
                hashes[h] = str(f)
        except:
            pass
    for f in Path(folder).rglob("*.png"):
        total += 1
        try:
            h = hashlib.md5(open(f,"rb").read()).hexdigest()
            if h in hashes:
                duplicates += 1
            else:
                hashes[h] = str(f)
        except:
            pass
    return total, len(hashes), duplicates

print("Counting RAW images (this may take 2-3 minutes)...")
raw_total, raw_unique, raw_dupes = count_unique("dataset/raw")
print(f"  Total Raw    : {raw_total:,}")
print(f"  Unique Raw   : {raw_unique:,}")
print(f"  Duplicates   : {raw_dupes:,}")
print(f"  Dupe Rate    : {raw_dupes/raw_total*100:.1f}%")

print("\nCounting CLEAN images...")
clean_total, clean_unique, clean_dupes = count_unique("dataset/clean")
print(f"  Total Clean  : {clean_total:,}")
print(f"  Unique Clean : {clean_unique:,}")
print(f"  Duplicates   : {clean_dupes:,}")
