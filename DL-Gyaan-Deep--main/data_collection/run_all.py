"""
BharatDrishti — Master Data Collection Runner
Sources: Bing + Openverse API
Target : 25,000 raw images → 20,000 clean images

Usage:
    python run_all.py
"""

import os, sys, time
from pathlib import Path

BING_TARGET       = 15000
OPENVERSE_TARGET  = 10000
TOTAL_TARGET      = 25000


def already_downloaded(folder):
    p = Path(folder)
    if not p.exists():
        return 0
    return sum(1 for _ in p.rglob("*.jpg")) + sum(1 for _ in p.rglob("*.png"))


def check_requirements():
    missing = []
    for pkg in ["requests", "bs4", "PIL", "tqdm"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"\n[ERROR] Missing packages: {missing}")
        print("Run: pip install requests beautifulsoup4 Pillow tqdm")
        sys.exit(1)
    print("[OK] All packages found")


def print_banner():
    print("\n" + "="*60)
    print("  BHARATDRISHTI — Indian Heritage Dataset Collector")
    print("="*60)
    print(f"  Target  : {TOTAL_TARGET:,} raw images")
    print(f"  Sources : Bing + Openverse API")
    print("="*60 + "\n")


def run_step(name, folder, target, scrape_fn):
    print(f"\n{'─'*60}")
    print(f"  {name}")
    print(f"{'─'*60}")
    try:
        existing = already_downloaded(folder)
        remaining = max(0, target - existing)
        print(f"  Already have: {existing:,}  |  Need: {remaining:,} more")
        if remaining == 0:
            print(f"  Target already met, skipping.")
            return existing
        return scrape_fn(target=remaining)
    except Exception as e:
        print(f"  [ERROR] {e}")
        import traceback; traceback.print_exc()
        return 0


def run_collection():
    print_banner()
    check_requirements()
    Path("dataset/raw").mkdir(parents=True, exist_ok=True)
    Path("dataset/clean").mkdir(parents=True, exist_ok=True)

    start = time.time()
    results = {}

    from bing_scraper       import scrape_bing
    from openverse_scraper  import scrape_openverse

    results["bing"]       = run_step("STEP 1/3 — Bing Images",   "dataset/raw/bing",       BING_TARGET,      scrape_bing)
    results["openverse"]  = run_step("STEP 2/3 — Openverse API", "dataset/raw/openverse",  OPENVERSE_TARGET, scrape_openverse)

    # ── Clean & Organize ─────────────────────────────────────────
    print(f"\n{'─'*60}")
    print("  STEP 3/3 — Cleaning & Deduplicating")
    print(f"{'─'*60}")
    try:
        from dataset_cleaner import clean_dataset
        results["final_clean"] = clean_dataset()
    except Exception as e:
        print(f"  [ERROR] {e}")
        results["final_clean"] = 0

    # ── Summary ──────────────────────────────────────────────────
    elapsed = time.time() - start
    h, m = int(elapsed // 3600), int((elapsed % 3600) // 60)

    print("\n" + "="*60)
    print("  BHARATDRISHTI DATASET COLLECTION COMPLETE")
    print("="*60)
    print(f"  Bing        : {results.get('bing',0):>8,} images")
    print(f"  Openverse   : {results.get('openverse',0):>8,} images")
    print(f"  {'─'*38}")
    total_raw = results.get('bing', 0) + results.get('openverse', 0)
    print(f"  Total Raw   : {total_raw:>8,} images")
    print(f"  After Clean : {results.get('final_clean',0):>8,} images")
    print(f"  Time Taken  : {h}h {m}m")
    print("="*60)
    print(f"\n  Images  : dataset/clean/")
    print(f"  Metadata: dataset/final_metadata.csv")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_collection()
