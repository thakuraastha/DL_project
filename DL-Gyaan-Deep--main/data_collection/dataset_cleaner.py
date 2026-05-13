"""
Dataset Cleaner — Fixed version
- MIN_SIZE = 224px (CNN standard, not MP-based)
- Handles state folders + source folders correctly
- img.verify() removed (causes false failures)
- Converts everything to RGB .jpg on copy
"""

import os, csv, hashlib, shutil
from pathlib import Path
from PIL import Image
from collections import defaultdict
from tqdm import tqdm

RAW_DIR    = "dataset/raw"
CLEAN_DIR  = "dataset/clean"
FINAL_META = "dataset/final_metadata.csv"
MIN_SIZE   = 224   # minimum width AND height in pixels

# Known source subfolders — everything else is a state/custom folder
SOURCE_DIRS = {
    "bing", "wikimedia", "wikipedia", "duckduckgo",
    "google", "openverse", "unsplash", "pixabay"
}


def get_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except Exception:
        return None


def get_category(img_path):
    """
    Determine category label from folder structure.
    raw/bing/Temples/img.jpg        → Temples
    raw/Rajasthan/img.jpg           → Rajasthan
    raw/Rajasthan/Amber_Fort/img.jpg → Rajasthan
    """
    parts = img_path.relative_to(RAW_DIR).parts
    if not parts:
        return "unknown"
    top = parts[0]
    if top in SOURCE_DIRS:
        # raw/bing/CategoryName/img.jpg
        return parts[1] if len(parts) > 1 else "unknown"
    else:
        # raw/StateName/... → use state name as category
        return top


def clean_dataset():
    Path(CLEAN_DIR).mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*65}")
    print("  Dataset Cleaner — Fixed (MIN_SIZE=224px)")
    print(f"{'='*65}\n")

    all_images = []
    for ext in ["*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG"]:
        all_images.extend(Path(RAW_DIR).rglob(ext))
    print(f"  Total raw files found : {len(all_images):,}")

    seen_hashes     = set()
    valid           = []
    removed_corrupt = 0
    removed_small   = 0
    removed_dupe    = 0

    print("  Validating (size check + dedup)...")
    for img_path in tqdm(all_images):
        # Hash first — fast duplicate check before opening image
        h_val = get_hash(img_path)
        if h_val is None:
            removed_corrupt += 1
            continue
        if h_val in seen_hashes:
            removed_dupe += 1
            continue

        # Open and check dimensions
        try:
            img = Image.open(img_path)
            w, h = img.size
            if w < MIN_SIZE or h < MIN_SIZE:
                removed_small += 1
                continue
            img.close()
        except Exception:
            removed_corrupt += 1
            continue

        seen_hashes.add(h_val)
        valid.append((img_path, h_val))

    print(f"\n  Valid unique images : {len(valid):,}")
    print(f"  Removed corrupt    : {removed_corrupt:,}")
    print(f"  Removed too small  : {removed_small:,}  (< {MIN_SIZE}px)")
    print(f"  Removed duplicates : {removed_dupe:,}")

    print("\n  Copying to clean folder...")
    records    = []
    cat_counts = defaultdict(int)

    for img_path, h_val in tqdm(valid):
        category = get_category(img_path)
        safe_cat = (
            category.replace(" ", "_")
                    .replace("/", "_")
                    .replace(":", "")
                    .replace("&", "and")[:60]
        )
        cat_dir = os.path.join(CLEAN_DIR, safe_cat)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        # Always save as .jpg
        dest_name = os.path.splitext(img_path.name)[0] + ".jpg"
        dest      = os.path.join(cat_dir, dest_name)

        if not os.path.exists(dest):
            try:
                img = Image.open(img_path)
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.save(dest, "JPEG", quality=90, optimize=True)
                img.close()
            except Exception:
                continue

        try:
            img = Image.open(dest)
            w, h = img.size
            img.close()
        except Exception:
            w, h = 0, 0

        cat_counts[safe_cat] += 1
        records.append({
            "filename": dest, "category": safe_cat,
            "hash": h_val, "width": w, "height": h
        })

    # Write metadata
    with open(FINAL_META, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "filename", "category", "hash", "width", "height"
        ])
        writer.writeheader()
        writer.writerows(records)

    print(f"\n{'='*65}")
    print(f"  CLEAN DATASET READY")
    print(f"  Total images   : {len(records):,}")
    print(f"  Categories     : {len(cat_counts)}")
    print(f"\n  All categories:")
    for cat, cnt in sorted(cat_counts.items(), key=lambda x: -x[1]):
        bar = "█" * min(int(cnt / 40), 45)
        print(f"    {cat:<48} {cnt:>5}  {bar}")
    print(f"\n  Saved to : {CLEAN_DIR}")
    print(f"  Metadata : {FINAL_META}")
    print(f"{'='*65}\n")
    return len(records)


if __name__ == "__main__":
    clean_dataset()
