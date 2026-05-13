"""
Bing Image Scraper — saves every valid image, no dedup during download
Parallel downloads with ThreadPoolExecutor
"""

import os, requests, csv, time, re, json
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from categories import ALL_SEARCH_QUERIES
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/bing"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 8
DELAY         = 1.0

SEARCH_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
}
DL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36",
    "Referer": "https://www.bing.com/",
}


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def fetch_bing_image_urls(query, count=80):
    """Scrape image URLs from Bing — paginates across multiple pages"""
    image_urls = []
    # Fetch 2 pages to get more images per query
    for first in [1, count + 1]:
        try:
            url = (
                f"https://www.bing.com/images/search"
                f"?q={requests.utils.quote(query)}&count={count}&first={first}"
            )
            resp = requests.get(url, headers=SEARCH_HEADERS, timeout=15)
            soup = BeautifulSoup(resp.text, "html.parser")

            for tag in soup.find_all("a", {"class": "iusc"}):
                m = tag.get("m", "")
                try:
                    u = json.loads(m).get("murl", "")
                    if u.startswith("http"):
                        image_urls.append(u)
                except Exception:
                    match = re.search(r'"murl":"(https?://[^"]+)"', m)
                    if match:
                        image_urls.append(match.group(1))

            for img in soup.find_all("img", {"class": "mimg"}):
                src = img.get("src") or img.get("data-src") or ""
                if src.startswith("http"):
                    image_urls.append(src)

        except Exception as e:
            print(f"  Bing error '{query}': {e}")
            break
        time.sleep(0.5)

    seen, unique = set(), []
    for u in image_urls:
        if u not in seen:
            seen.add(u)
            unique.append(u)
    return unique[:count * 2]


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


def scrape_bing(target=50000, images_per_query=80):
    """
    Runs ALL queries completely — no early stop.
    target is a safety cap only (set very high to run everything).
    """
    setup_dirs()

    file_exists = os.path.exists(METADATA_FILE)
    meta_file = open(METADATA_FILE, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(meta_file, fieldnames=[
        "filename", "category", "source", "url", "hash", "width", "height"
    ])
    if not file_exists:
        writer.writeheader()

    total_downloaded = 0
    total_queries    = len(ALL_SEARCH_QUERIES)

    print(f"\n{'='*60}")
    print(f"  Bing Scraper  |  Queries: {total_queries}  |  Threads: {WORKERS}")
    print(f"  Running ALL queries to maximize dataset size")
    print(f"{'='*60}\n")

    for idx, item in enumerate(ALL_SEARCH_QUERIES, 1):
        query    = item["query"]
        category = item["category"]
        label    = item["label"]

        cat_dir = os.path.join(OUTPUT_DIR, category)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        # Skip query if already has enough images for this label
        safe_label = label.replace(" ", "_").replace("/", "_")[:60]
        existing_for_label = len(list(Path(cat_dir).glob(f"{safe_label}_*.jpg")))
        if existing_for_label >= images_per_query * 2:
            print(f"  [{idx}/{total_queries}] SKIP {query[:45]:<45} (already {existing_for_label})")
            continue

        urls = fetch_bing_image_urls(query, count=images_per_query)
        print(f"  [{idx}/{total_queries}] {query[:45]:<45} → {len(urls)} URLs", end="", flush=True)

        if not urls:
            print()
            time.sleep(DELAY)
            continue

        tasks = []
        for i, url in enumerate(urls):
            path_no_ext = os.path.join(cat_dir, f"{safe_label}_{i}")
            tasks.append((url, path_no_ext, url, category))

        q_count = 0
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(download_one, (t[0], t[1])): t for t in tasks}
            for future in as_completed(futures):
                _, _, img_url, cat = futures[future]
                final_path, img_hash = future.result()
                if not final_path or img_hash == "exists":
                    continue
                w, h = get_image_dimensions(final_path)
                writer.writerow({
                    "filename": final_path, "category": cat,
                    "source": "bing", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                q_count += 1

        print(f"  →  saved {q_count}  |  total {total_downloaded}")
        time.sleep(DELAY)

    meta_file.close()
    print(f"\n{'='*60}")
    print(f"  Bing complete — {total_downloaded} new images downloaded")
    print(f"{'='*60}\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_bing()
