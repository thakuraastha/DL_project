"""
Complete CLEAN dataset analysis — prints full statistics to terminal
"""
import hashlib
from pathlib import Path
from PIL import Image
from collections import defaultdict

CLEAN_DIR = "dataset/clean"

print("=" * 65)
print("  BHARATDRISHTI — CLEAN DATASET COMPLETE ANALYSIS")
print("=" * 65)

all_images = list(Path(CLEAN_DIR).rglob("*.jpg")) + \
             list(Path(CLEAN_DIR).rglob("*.jpeg")) + \
             list(Path(CLEAN_DIR).rglob("*.png"))

total = len(all_images)
print(f"\n  Scanning {total:,} files...\n")

hashes        = {}
duplicates    = 0
corrupt       = 0
valid         = 0
total_size_mb = 0

category_counts = defaultdict(int)
size_buckets    = defaultdict(int)
format_counts   = defaultdict(int)
width_list      = []
height_list     = []

for img_path in all_images:
    parts    = img_path.relative_to(CLEAN_DIR).parts
    category = parts[0] if len(parts) > 0 else "unknown"
    format_counts[img_path.suffix.lower()] += 1

    try:
        size_mb = img_path.stat().st_size / (1024 * 1024)
        total_size_mb += size_mb
    except:
        pass

    try:
        h = hashlib.md5(open(img_path, "rb").read()).hexdigest()
        if h in hashes:
            duplicates += 1
            continue
        hashes[h] = str(img_path)
    except:
        corrupt += 1
        continue

    try:
        img = Image.open(img_path)
        w, h_px = img.size
        valid += 1
        category_counts[category] += 1
        width_list.append(w)
        height_list.append(h_px)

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
print(f"  Total files             : {total:>8,}")
print(f"  Unique images           : {unique:>8,}")
print(f"  Duplicates              : {duplicates:>8,}")
print(f"  Corrupt                 : {corrupt:>8,}")
print(f"  Valid images            : {valid:>8,}")
print(f"  Total size              : {total_size_mb:>7.1f} MB  ({total_size_mb/1024:.2f} GB)")

if width_list:
    avg_w = sum(width_list) // len(width_list)
    avg_h = sum(height_list) // len(height_list)
    print(f"  Avg resolution          : {avg_w} x {avg_h} px")
    print(f"  Min resolution          : {min(width_list)} x {min(height_list)} px")
    print(f"  Max resolution          : {max(width_list)} x {max(height_list)} px")

print("\n" + "=" * 65)
print("  2. IMAGES PER CATEGORY (sorted by count)")
print("=" * 65)
for cat, cnt in sorted(category_counts.items(), key=lambda x: -x[1]):
    bar = "█" * min(int(cnt / 30), 50)
    print(f"  {cat:<48} {cnt:>5}  {bar}")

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
print("  5. CATEGORY COVERAGE")
print("=" * 65)
print(f"  Total categories        : {len(category_counts)}")
cats_above_100  = sum(1 for c in category_counts.values() if c >= 100)
cats_above_50   = sum(1 for c in category_counts.values() if c >= 50)
cats_below_50   = sum(1 for c in category_counts.values() if c < 50)
print(f"  Categories >= 100 imgs  : {cats_above_100}")
print(f"  Categories >= 50 imgs   : {cats_above_50}")
print(f"  Categories < 50 imgs    : {cats_below_50}  (need more data)")

print("\n" + "=" * 65)
print("  6. FINAL SUMMARY")
print("=" * 65)
print(f"  Clean unique images     : {valid:,}")
print(f"  Ready for training      : {'YES' if valid >= 10000 else 'NEEDS MORE DATA'}")
print(f"  Dataset size on disk    : {total_size_mb:.0f} MB")
print("=" * 65)
