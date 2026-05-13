"""
DuckDuckGo Image Scraper — saves every valid image, no dedup during download
JSON endpoint with HTML fallback + parallel downloads
"""

import os, requests, csv, time, re
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from categories import ALL_SEARCH_QUERIES
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/duckduckgo"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 8
DELAY         = 1.5

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://duckduckgo.com/",
}
DL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36",
}


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def get_ddg_token(query):
    try:
        r = requests.get("https://duckduckgo.com/",
                         params={"q": query}, headers=HEADERS, timeout=15)
        for pattern in [r'vqd=([\d-]+)', r'"vqd":"([^"]+)"']:
            m = re.search(pattern, r.text)
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


def fetch_ddg_images(query, count=50):
    image_urls = []

    # Method 1: JSON endpoint
    vqd = get_ddg_token(query)
    if vqd:
        try:
            params = {
                "l": "us-en", "o": "json", "q": query,
                "vqd": vqd, "f": ",,,,,", "p": "1",
            }
            r = requests.get("https://duckduckgo.com/i.js",
                             params=params, headers=HEADERS, timeout=15)
            for result in r.json().get("results", [])[:count]:
                url = result.get("image", "")
                if url.startswith("http"):
                    image_urls.append(url)
        except Exception as e:
            print(f"  DDG JSON error: {e}")

    # Method 2: HTML fallback
    if len(image_urls) < 5:
        try:
            search_url = f"https://duckduckgo.com/?q={requests.utils.quote(query)}&iax=images&ia=images"
            r = requests.get(search_url, headers=HEADERS, timeout=15)
            soup = BeautifulSoup(r.text, "html.parser")
            for img in soup.find_all("img"):
                src = img.get("src") or img.get("data-src") or ""
                if src.startswith("http") and "duckduckgo" not in src:
                    image_urls.append(src)
        except Exception:
            pass

    seen, unique = set(), []
    for u in image_urls:
        if u not in seen:
            seen.add(u)
            unique.append(u)
    return unique[:count]


def download_one(args):
    img_url, save_path_no_ext = args
    if os.path.exists(save_path_no_ext + ".jpg"):
        return save_path_no_ext + ".jpg", "exists"
    try:
        r = requests.get(img_url, headers=DL_HEADERS, timeout=20)
        if r.status_code == 200 and len(r.content) > 5000:
            return save_as_jpg(r.content, save_path_no_ext)
    except Exception:
        pass
    return None, None


def scrape_duckduckgo(target=4000, images_per_query=50):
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
    print(f"  DuckDuckGo Scraper  |  Target: {target}  |  Threads: {WORKERS}")
    print(f"{'='*60}\n")

    for item in ALL_SEARCH_QUERIES:
        if total_downloaded >= target:
            break

        query    = item["query"]
        category = item["category"]
        label    = item["label"]

        cat_dir = os.path.join(OUTPUT_DIR, category)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        urls = fetch_ddg_images(query, count=images_per_query)
        print(f"  [DDG] {query[:50]:<50} → {len(urls)} URLs", end="", flush=True)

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
                    "source": "duckduckgo", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                q_count += 1

        print(f"  →  saved {q_count}  |  total {total_downloaded}")
        time.sleep(DELAY)

    meta_file.close()
    print(f"\n  DuckDuckGo done — {total_downloaded} images\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_duckduckgo(target=4000)
