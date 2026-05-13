"""
Wikipedia Image Scraper — saves every valid image, no cross-page dedup
Batch URL resolution + parallel downloads
"""

import os, requests, time, csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/wikipedia"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 10
HEADERS = {"User-Agent": "BharatDrishti-DataCollector/1.0 (educational research)"}

WIKIPEDIA_PAGES = [
    "Taj Mahal", "Agra Fort", "Fatehpur Sikri", "Qutb Minar",
    "Red Fort", "Humayun's Tomb", "Ajanta Caves", "Ellora Caves",
    "Hampi", "Konark Sun Temple", "Khajuraho temples",
    "Sanchi Stupa", "Mahabalipuram", "Nalanda", "Bodh Gaya",
    "Amber Fort", "Mehrangarh Fort", "Chittorgarh Fort",
    "Golconda Fort", "Gwalior Fort", "Jaisalmer Fort",
    "Kumbhalgarh Fort", "Daulatabad Fort", "Bekal Fort",
    "Raigad Fort", "Sinhagad", "Purana Qila",
    "Mysore Palace", "Hawa Mahal", "City Palace, Jaipur",
    "City Palace, Udaipur", "Umaid Bhawan Palace",
    "Laxmi Vilas Palace", "Chowmahalla Palace",
    "Victoria Memorial, Kolkata", "Gateway of India",
    "India Gate", "Chhatrapati Shivaji Terminus",
    "Rashtrapati Bhavan", "Cellular Jail",
    "Brihadeeswarar Temple", "Meenakshi Amman Temple",
    "Somnath Temple", "Golden Temple, Amritsar",
    "Kashi Vishwanath Temple", "Jagannath Temple, Puri",
    "Lingaraja Temple", "Shore Temple",
    "Dilwara Temples", "Ranakpur Jain temple",
    "Vittala Temple", "Badami cave temples",
    "Elephanta Caves", "Belur Math",
    "Kedarnath Temple", "Badrinath Temple",
    "Kamakhya Temple", "Sun Temple, Modhera",
    "Rani ki vav", "Adalaj stepwell",
    "Chand Baori", "Agrasen ki Baoli",
    "Tawang Monastery", "Hemis Monastery",
    "Thiksey Monastery", "Rumtek Monastery",
    "Shravanabelagola", "Palitana",
    "Jama Masjid, Delhi", "Bibi Ka Maqbara",
    "Itmad-ud-Daulah", "Akbar's tomb",
    "National Museum, New Delhi", "Indian Museum",
    "Salar Jung Museum", "Albert Hall Museum",
    "Varanasi", "Har Ki Pauri",
    "Pattadakal", "Aihole", "Badami",
    "Lepakshi", "Gangaikonda Cholapuram",
    "Airavatesvara Temple", "Mahabodhi Temple",
    "Sarnath", "Champaner", "Dholavira", "Lothal",
    "Murud-Janjira", "Sindhudurg Fort",
    "Rohtas Fort", "Kangra Fort",
    "Cooch Behar Palace", "Padmanabhapuram Palace",
    "Mattancherry Palace", "Napier Museum",
    "Thirumalai Nayakkar Palace", "Kailasa temple, Ellora",
    "Udayagiri Caves", "Raigad Fort",
    "Jaisalmer", "Jodhpur", "Udaipur",
    "Khajuraho", "Orchha", "Mandu",
    "Bidar Fort", "Gulbarga Fort",
    "Hoysaleswara Temple", "Chennakeshava Temple",
    "Brihadamba Temple", "Gangaikonda Cholapuram",
    "Mukteshwar Temple", "Parasuramesvara Temple",
    "Lingaraja Temple", "Rajarani Temple",
]


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def get_page_image_titles(page_title):
    params = {
        "action": "query", "titles": page_title,
        "prop": "images", "imlimit": 100, "format": "json",
    }
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php",
                         params=params, headers=HEADERS, timeout=15)
        titles = []
        for page in r.json().get("query", {}).get("pages", {}).values():
            for img in page.get("images", []):
                t = img["title"]
                if t.lower().endswith((".jpg", ".jpeg", ".png")):
                    titles.append(t)
        return titles
    except Exception:
        return []


def resolve_urls_batch(file_titles):
    result = {}
    for i in range(0, len(file_titles), 50):
        batch = file_titles[i:i+50]
        params = {
            "action": "query", "titles": "|".join(batch),
            "prop": "imageinfo", "iiprop": "url", "format": "json",
        }
        try:
            r = requests.get("https://en.wikipedia.org/w/api.php",
                             params=params, headers=HEADERS, timeout=15)
            for page in r.json().get("query", {}).get("pages", {}).values():
                info = page.get("imageinfo", [])
                if info and info[0].get("url"):
                    result[page.get("title", "")] = info[0]["url"]
        except Exception as e:
            print(f"  Batch resolve error: {e}")
        time.sleep(0.1)
    return result


def download_one(args):
    img_url, save_path_no_ext = args
    if os.path.exists(save_path_no_ext + ".jpg"):
        return save_path_no_ext + ".jpg", "exists"
    try:
        r = requests.get(img_url, headers=HEADERS, timeout=25)
        if r.status_code == 200 and len(r.content) > 3000:
            return save_as_jpg(r.content, save_path_no_ext)
    except Exception:
        pass
    return None, None


def scrape_wikipedia(target=3000):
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
    print(f"  Wikipedia Scraper  |  Target: {target}  |  Threads: {WORKERS}")
    print(f"{'='*60}\n")

    for page_title in WIKIPEDIA_PAGES:
        if total_downloaded >= target:
            break

        page_dir = os.path.join(
            OUTPUT_DIR,
            page_title.replace(" ", "_").replace("/", "_").replace(",", "")[:80]
        )
        Path(page_dir).mkdir(parents=True, exist_ok=True)

        img_titles = get_page_image_titles(page_title)
        if not img_titles:
            continue

        url_map = resolve_urls_batch(img_titles)
        print(f"  [{page_title}] {len(img_titles)} imgs → {len(url_map)} URLs", end="", flush=True)

        tasks = []
        for title, img_url in url_map.items():
            safe = os.path.splitext(
                title.replace("File:", "").replace(" ", "_").replace("/", "_")
            )[0][:100]
            tasks.append((img_url, os.path.join(page_dir, safe), img_url, page_title))

        page_count = 0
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
                    "source": "wikipedia", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                page_count += 1

        print(f"  →  saved {page_count}  |  total {total_downloaded}")

    meta_file.close()
    print(f"\n  Wikipedia done — {total_downloaded} images\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_wikipedia(target=3000)
