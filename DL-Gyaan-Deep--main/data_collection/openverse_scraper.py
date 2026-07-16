"""
Openverse API Scraper — Creative Commons licensed images
Free API, high rate limit with key
API Docs: https://api.openverse.org/v1/
"""

import os, requests, csv, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/openverse"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 10
DELAY         = 0.3  # fast with API key

API_KEY = os.getenv('OPENVERSE_API_KEY', '')
BASE_URL = "https://api.openverse.org/v1/images/"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "User-Agent": "BharatDrishti-DataCollector/1.0 (educational research)",
}
DL_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36",
}

# Search queries specifically tuned for Openverse's CC-licensed content
OPENVERSE_QUERIES = [
    # Broad terms work better on Openverse
    ("india monument", "Monuments_and_Memorials"),
    ("india temple", "Temples"),
    ("india fort", "Forts"),
    ("india palace", "Palaces"),
    ("india heritage", "UNESCO_World_Heritage"),
    ("india ruins", "Archaeological_Sites"),
    ("india mosque", "Mughal_Architecture"),
    ("india stupa", "Buddhist_and_Jain_Heritage"),
    ("india cave temple", "Rock_Cut_Architecture"),
    ("india ghat river", "Ghats_and_Riverfront"),
    ("india stepwell", "Stepwells_and_Water_Heritage"),
    ("india museum", "Museums"),
    ("taj mahal", "UNESCO_World_Heritage"),
    ("hampi karnataka", "UNESCO_World_Heritage"),
    ("ajanta caves", "Rock_Cut_Architecture"),
    ("ellora caves", "Rock_Cut_Architecture"),
    ("red fort delhi", "Mughal_Architecture"),
    ("qutub minar", "Mughal_Architecture"),
    ("amber fort jaipur", "Forts"),
    ("mehrangarh fort", "Forts"),
    ("golconda fort", "Forts"),
    ("chittorgarh fort", "Forts"),
    ("mysore palace", "Palaces"),
    ("hawa mahal jaipur", "Palaces"),
    ("city palace udaipur", "Palaces"),
    ("golden temple amritsar", "Temples"),
    ("varanasi ghat", "Ghats_and_Riverfront"),
    ("bodh gaya", "Buddhist_and_Jain_Heritage"),
    ("sanchi stupa", "Buddhist_and_Jain_Heritage"),
    ("konark sun temple", "UNESCO_World_Heritage"),
    ("khajuraho temple", "UNESCO_World_Heritage"),
    ("mahabalipuram", "Rock_Cut_Architecture"),
    ("fatehpur sikri", "UNESCO_World_Heritage"),
    ("humayun tomb", "Mughal_Architecture"),
    ("victoria memorial kolkata", "Colonial_Heritage"),
    ("gateway india mumbai", "Colonial_Heritage"),
    ("india gate delhi", "Colonial_Heritage"),
    ("brihadeeswarar temple", "Temples"),
    ("meenakshi temple madurai", "Temples"),
    ("tirupati temple", "Temples"),
    ("kedarnath temple", "Temples"),
    ("badrinath temple", "Temples"),
    ("elephanta caves", "Rock_Cut_Architecture"),
    ("nalanda ruins", "Buddhist_and_Jain_Heritage"),
    ("lothal indus valley", "Archaeological_Sites"),
    ("dholavira gujarat", "Archaeological_Sites"),
    ("rani ki vav", "Stepwells_and_Water_Heritage"),
    ("chand baori", "Stepwells_and_Water_Heritage"),
    ("pattadakal temple", "Temples"),
    ("belur temple karnataka", "Temples"),
    ("halebidu temple", "Temples"),
    ("lepakshi temple", "Temples"),
    ("charminar hyderabad", "Monuments_and_Memorials"),
    ("gol gumbaz bijapur", "Monuments_and_Memorials"),
    ("bara imambara lucknow", "Monuments_and_Memorials"),
    ("cellular jail andaman", "Colonial_Heritage"),
    ("rashtrapati bhavan", "Colonial_Heritage"),
    ("tawang monastery", "Buddhist_and_Jain_Heritage"),
    ("hemis monastery ladakh", "Buddhist_and_Jain_Heritage"),
    ("ranakpur jain temple", "Buddhist_and_Jain_Heritage"),
    ("shravanabelagola", "Buddhist_and_Jain_Heritage"),
    ("orchha madhya pradesh", "Archaeological_Sites"),
    ("mandu ruins", "Archaeological_Sites"),
    ("bidar fort karnataka", "Forts"),
    ("bekal fort kerala", "Forts"),
    ("sindhudurg fort", "Forts"),
    ("raigad fort maharashtra", "Forts"),
    ("sinhagad fort pune", "Forts"),
    ("jaisalmer fort", "Forts"),
    ("kumbhalgarh fort", "Forts"),
    ("india ancient architecture", "Archaeological_Sites"),
    ("india historical building", "Monuments_and_Memorials"),
    ("india religious site", "Temples"),
    ("rajasthan architecture", "Palaces"),
    ("mughal architecture india", "Mughal_Architecture"),
    ("dravidian temple architecture", "Temples"),
    ("buddhist monastery india", "Buddhist_and_Jain_Heritage"),
    ("jain temple india", "Buddhist_and_Jain_Heritage"),
    ("india colonial building", "Colonial_Heritage"),
    ("india archaeological site", "Archaeological_Sites"),
]


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def fetch_openverse_urls(query, page_size=50, pages=5):
    """Fetch image URLs from Openverse API across multiple pages"""
    all_urls = []
    for page in range(1, pages + 1):
        try:
            params = {
                "q": query,
                "page_size": page_size,
                "page": page,
                "license_type": "all",   # include all CC licenses
                "media_type": "image",
            }
            r = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
            if r.status_code == 200:
                data = r.json()
                results = data.get("results", [])
                if not results:
                    break
                for item in results:
                    url = item.get("url", "")
                    if url and url.startswith("http"):
                        all_urls.append(url)
                # Stop if we got less than page_size (last page)
                if len(results) < page_size:
                    break
            elif r.status_code == 429:
                print(f"  Rate limited, waiting 5s...")
                time.sleep(5)
                break
            else:
                break
        except Exception as e:
            print(f"  Openverse error '{query}' page {page}: {e}")
            break
        time.sleep(DELAY)

    return all_urls


def download_one(args):
    img_url, save_path_no_ext = args
    if os.path.exists(save_path_no_ext + ".jpg"):
        return save_path_no_ext + ".jpg", "exists"
    try:
        r = requests.get(img_url, headers=DL_HEADERS, timeout=25)
        if r.status_code == 200 and len(r.content) > 3000:
            return save_as_jpg(r.content, save_path_no_ext)
    except Exception:
        pass
    return None, None


def scrape_openverse(target=8000):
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
    print(f"  Openverse Scraper  |  Target: {target}  |  Threads: {WORKERS}")
    print(f"  API Key: {API_KEY[:8]}...")
    print(f"{'='*60}\n")

    for query, category in OPENVERSE_QUERIES:
        if total_downloaded >= target:
            break

        cat_dir = os.path.join(OUTPUT_DIR, category)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        urls = fetch_openverse_urls(query, page_size=50, pages=5)
        print(f"  [Openverse] {query:<45} → {len(urls)} URLs", end="", flush=True)

        if not urls:
            print()
            continue

        tasks = []
        for i, url in enumerate(urls):
            safe = query.replace(" ", "_").replace("/", "_")[:60]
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
                    "source": "openverse", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                q_count += 1
                if total_downloaded % 500 == 0:
                    print(f"\n  >> {total_downloaded}/{target} downloaded")

        print(f"  →  saved {q_count}  |  total {total_downloaded}")

    meta_file.close()
    print(f"\n  Openverse done — {total_downloaded} images\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_openverse(target=8000)
