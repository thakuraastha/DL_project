"""
Unsplash Scraper — scrapes image URLs from Unsplash search HTML page
No API key needed
"""

import os, requests, csv, time, re
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from categories import ALL_SEARCH_QUERIES
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/unsplash"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 8
DELAY         = 1.5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}
DL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36",
    "Referer": "https://unsplash.com/",
}


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def fetch_unsplash_urls(query, count=30):
    urls = []
    try:
        search_url = f"https://unsplash.com/s/photos/{requests.utils.quote(query.replace(' ', '-'))}"
        r = requests.get(search_url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(r.text, "html.parser")

        # Extract from img srcset — Unsplash CDN URLs
        for img in soup.find_all("img"):
            srcset = img.get("srcset", "") or img.get("data-srcset", "")
            src    = img.get("src", "")

            # Parse srcset — pick largest
            if srcset:
                parts = [p.strip().split(" ")[0] for p in srcset.split(",") if p.strip()]
                for p in reversed(parts):
                    if "images.unsplash.com" in p:
                        urls.append(p)
                        break

            # Direct src
            if "images.unsplash.com" in src:
                urls.append(src)

        # Also extract from JSON blobs in script tags
        for script in soup.find_all("script"):
            text = script.string or ""
            found = re.findall(r'https://images\.unsplash\.com/photo-[^\s"\'\\?]+', text)
            for f in found:
                # Add quality params
                urls.append(f + "?w=800&q=80&fm=jpg")

    except Exception as e:
        print(f"  Unsplash error '{query}': {e}")

    seen, unique = set(), []
    for u in urls:
        base = u.split("?")[0]  # dedupe by base URL
        if base not in seen and "unsplash.com" in u:
            seen.add(base)
            unique.append(u)
    return unique[:count]


def download_one(args):
    img_url, save_path_no_ext = args
    if os.path.exists(save_path_no_ext + ".jpg"):
        return save_path_no_ext + ".jpg", "exists"
    try:
        r = requests.get(img_url, headers=DL_HEADERS, timeout=25)
        if r.status_code == 200 and len(r.content) > 5000:
            return save_as_jpg(r.content, save_path_no_ext)
    except Exception:
        pass
    return None, None


def scrape_unsplash(target=8000, images_per_query=30):
    setup_dirs()

    file_exists = os.path.exists(METADATA_FILE)
    meta_file = open(METADATA_FILE, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(meta_file, fieldnames=[
        "filename", "category", "source", "url", "hash", "width", "height"
    ])
    if not file_exists:
        writer.writeheader()

    total_downloaded = 0

    print(f"\n{'='*60}")
    print(f"  Unsplash Scraper  |  Target: {target}  |  Threads: {WORKERS}")
    print(f"{'='*60}\n")

    for item in ALL_SEARCH_QUERIES:
        if total_downloaded >= target:
            break

        query    = item["query"]
        category = item["category"]
        label    = item["label"]

        cat_dir = os.path.join(OUTPUT_DIR, category)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        urls = fetch_unsplash_urls(query, count=images_per_query)
        print(f"  [Unsplash] {query[:48]:<48} → {len(urls)} URLs", end="", flush=True)

        if not urls:
            print()
            time.sleep(DELAY)
            continue

        tasks = []
        for i, url in enumerate(urls):
            safe = label.replace(" ", "_").replace("/", "_")[:60]
            path_no_ext = os.path.join(cat_dir, f"{safe}_{i}")
            tasks.append((url, path_no_ext, url, category))

        q_count = 0
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(download_one, (t[0], t[1])): t for t in tasks}
            for future in as_completed(futures):
                if total_downloaded >= target:
                    break
                _, _, img_url, cat = futures[future]
                final_path, img_hash = future.result()
                if not final_path or img_hash == "exists":
                    continue
                w, h = get_image_dimensions(final_path)
                writer.writerow({
                    "filename": final_path, "category": cat,
                    "source": "unsplash", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                q_count += 1

        print(f"  →  saved {q_count}  |  total {total_downloaded}")
        time.sleep(DELAY)

    meta_file.close()
    print(f"\n  Unsplash done — {total_downloaded} images\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_unsplash(target=8000)
