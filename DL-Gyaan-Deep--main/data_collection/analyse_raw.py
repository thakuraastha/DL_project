"""
Complete RAW dataset analysis — prints full statistics to terminal
"""
import hashlib, os
from pathlib import Path
from PIL import Image
from collections import defaultdict

RAW_DIR = "dataset/raw"

print("=" * 65)
print("  BHARATDRISHTI — RAW DATASET COMPLETE ANALYSIS")
print("=" * 65)

all_images = list(Path(RAW_DIR).rglob("*.jpg")) + \
             list(Path(RAW_DIR).rglob("*.jpeg")) + \
             list(Path(RAW_DIR).rglob("*.png"))

total = len(all_images)
print(f"\n  Scanning {total:,} files...\n")

hashes        = {}
duplicates    = 0
corrupt       = 0
too_small     = 0
valid         = 0
total_size_mb = 0

source_counts   = defaultdict(int)
category_counts = defaultdict(int)
size_buckets    = defaultdict(int)  # resolution buckets
format_counts   = defaultdict(int)

for img_path in all_images:
    # Source = top-level folder under raw/
    parts = img_path.relative_to(RAW_DIR).parts
    source   = parts[0] if len(parts) > 0 else "unknown"
    category = parts[1] if len(parts) > 1 else source

    source_counts[source] += 1
    format_counts[img_path.suffix.lower()] += 1

    # File size
    try:
        size_mb = img_path.stat().st_size / (1024 * 1024)
        total_size_mb += size_mb
    except:
        pass

    # Hash for duplicate detection
    try:
        h = hashlib.md5(open(img_path, "rb").read()).hexdigest()
        if h in hashes:
            duplicates += 1
            continue
        hashes[h] = str(img_path)
    except:
        corrupt += 1
        continue

    # Image validation
    try:
        img = Image.open(img_path)
        w, h_px = img.size
        if w < 100 or h_px < 100:
            too_small += 1
            continue
        valid += 1
        category_counts[source] += 1

        # Resolution bucket
        mp = (w * h_px) / 1_000_000
        if mp < 0.1:
            size_buckets["< 0.1 MP (tiny)"] += 1
        elif mp < 0.5:
            size_buckets["0.1–0.5 MP (small)"] += 1
        elif mp < 2.0:
            size_buckets["0.5–2 MP (medium)"] += 1
        elif mp < 8.0:
            size_buckets["2–8 MP (good)"] += 1
        else:
            size_buckets["> 8 MP (high-res)"] += 1
    except:
        corrupt += 1

unique = len(hashes)

print("=" * 65)
print("  1. OVERALL COUNTS")
print("=" * 65)
print(f"  Total files scanned     : {total:>8,}")
print(f"  Unique images (by hash) : {unique:>8,}")
print(f"  Duplicate images        : {duplicates:>8,}  ({duplicates/total*100:.1f}%)")
print(f"  Corrupt / unreadable    : {corrupt:>8,}")
print(f"  Too small (< 100px)     : {too_small:>8,}")
print(f"  Valid unique images     : {valid:>8,}")
print(f"  Total dataset size      : {total_size_mb:>7.1f} MB  ({total_size_mb/1024:.2f} GB)")

print("\n" + "=" * 65)
print("  2. IMAGES PER SOURCE / STATE FOLDER")
print("=" * 65)
for src, cnt in sorted(source_counts.items(), key=lambda x: -x[1]):
    bar = "█" * min(int(cnt / 50), 40)
    print(f"  {src:<45} {cnt:>5}  {bar}")

print("\n" + "=" * 65)
print("  3. FILE FORMAT BREAKDOWN")
print("=" * 65)
for fmt, cnt in sorted(format_counts.items(), key=lambda x: -x[1]):
    print(f"  {fmt:<10} : {cnt:,}")

print("\n" + "=" * 65)
print("  4. RESOLUTION / QUALITY DISTRIBUTION")
print("=" * 65)
for bucket, cnt in sorted(size_buckets.items()):
    pct = cnt / valid * 100 if valid else 0
    print(f"  {bucket:<25} : {cnt:>6,}  ({pct:.1f}%)")

print("\n" + "=" * 65)
print("  5. SUMMARY")
print("=" * 65)
print(f"  Usable for training     : {valid:,} images")
print(f"  Duplicate rate          : {duplicates/total*100:.1f}%")
print(f"  Data quality            : {'GOOD' if duplicates/total < 0.1 else 'NEEDS CLEANING'}")
print("=" * 65)
