"""
Wikimedia Commons Scraper — crawls subcategories recursively to get maximum images
"""

import os, requests, time, csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from image_utils import save_as_jpg, get_image_dimensions

OUTPUT_DIR    = "dataset/raw/wikimedia"
METADATA_FILE = "dataset/metadata.csv"
WORKERS       = 10
HEADERS = {"User-Agent": "BharatDrishti-DataCollector/1.0 (educational research)"}

WIKIMEDIA_CATEGORIES = [
    "Forts_in_India", "Temples_in_India", "Palaces_in_India",
    "Mosques_in_India", "Churches_in_India", "Buddhist_temples_in_India",
    "Jain_temples_in_India", "Caves_in_India", "Ghats_in_India",
    "Museums_in_India", "Mughal_architecture", "Dravidian_architecture",
    "Rajput_architecture", "Rock-cut_architecture_in_India",
    "Hampi", "Taj_Mahal", "Red_Fort", "Qutb_Minar_complex",
    "Ajanta_Caves", "Ellora_Caves", "Konark_Sun_Temple",
    "Mahabalipuram", "Sanchi", "Fatehpur_Sikri",
    "Amber_Fort", "Mehrangarh_Fort", "Golconda_Fort",
    "Mysore_Palace", "Victoria_Memorial,_Kolkata",
    "Gateway_of_India", "India_Gate,_New_Delhi",
    "Nalanda", "Bodh_Gaya", "Varanasi", "Khajuraho_temples",
    "Monuments_in_India", "Stepwells_in_India",
    "Chittorgarh_Fort", "Gwalior_Fort", "Jaisalmer_Fort",
    "Humayun's_Tomb", "Kumbhalgarh_Fort", "Bekal_Fort",
    "Cellular_Jail", "Rashtrapati_Bhavan",
    "Brihadeeswarar_Temple", "Meenakshi_Amman_Temple",
    "Lingaraja_Temple", "Shore_Temple_Mahabalipuram",
    "Vittala_Temple", "Badami_cave_temples",
    "Elephanta_Caves", "Kedarnath_Temple",
    "Rani_ki_vav", "Chand_Baori",
    "Tawang_Monastery", "Hemis_Monastery",
    "Pattadakal", "Sarnath", "Dholavira",
    "Chhatrapati_Shivaji_Terminus", "Hawa_Mahal",
    "Somnath_Temple", "Golden_Temple,_Amritsar",
    "Jagannath_Temple,_Puri", "Dilwara_Temples",
    "Ranakpur_Jain_temple", "Bibi_Ka_Maqbara",
    "Hoysala_architecture", "Chalukya_architecture",
    "Buddhist_monuments_in_India", "Stupas_in_India",
    "Stepwells", "Water_tanks_in_India",
    "Colonial_architecture_in_India",
    "Heritage_sites_in_India",
]


def setup_dirs():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(exist_ok=True)


def get_all_files_in_category(category, max_files=800):
    """
    Get files from a category AND its subcategories.
    Uses cmcontinue pagination to get all files, not just first 3.
    """
    api = "https://commons.wikimedia.org/w/api.php"
    all_files = []

    # Step 1: Get direct files with full pagination
    cmcontinue = None
    while len(all_files) < max_files:
        params = {
            "action": "query", "list": "categorymembers",
            "cmtitle": f"Category:{category}",
            "cmtype": "file",          # files only
            "cmlimit": "max",          # max allowed = 500
            "format": "json",
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        try:
            r = requests.get(api, params=params, headers=HEADERS, timeout=20)
            data = r.json()
            for m in data.get("query", {}).get("categorymembers", []):
                t = m["title"]
                if t.lower().endswith((".jpg", ".jpeg", ".png")):
                    all_files.append(t)
            cmcontinue = data.get("continue", {}).get("cmcontinue")
            if not cmcontinue:
                break
        except Exception as e:
            print(f"  Pagination error [{category}]: {e}")
            break

    # Step 2: Get subcategories and crawl one level deep
    if len(all_files) < max_files:
        try:
            params = {
                "action": "query", "list": "categorymembers",
                "cmtitle": f"Category:{category}",
                "cmtype": "subcat",
                "cmlimit": "50",
                "format": "json",
            }
            r = requests.get(api, params=params, headers=HEADERS, timeout=20)
            subcats = [
                m["title"].replace("Category:", "")
                for m in r.json().get("query", {}).get("categorymembers", [])
            ]
            for subcat in subcats[:10]:  # limit to 10 subcats per category
                if len(all_files) >= max_files:
                    break
                sub_params = {
                    "action": "query", "list": "categorymembers",
                    "cmtitle": f"Category:{subcat}",
                    "cmtype": "file", "cmlimit": "max", "format": "json",
                }
                try:
                    r2 = requests.get(api, params=sub_params, headers=HEADERS, timeout=20)
                    for m in r2.json().get("query", {}).get("categorymembers", []):
                        t = m["title"]
                        if t.lower().endswith((".jpg", ".jpeg", ".png")):
                            all_files.append(t)
                    time.sleep(0.1)
                except Exception:
                    pass
        except Exception as e:
            print(f"  Subcat error [{category}]: {e}")

    return list(dict.fromkeys(all_files))[:max_files]  # dedupe, keep order


def get_image_urls_batch(filenames):
    """50 files per API call"""
    api, result = "https://commons.wikimedia.org/w/api.php", {}
    for i in range(0, len(filenames), 50):
        batch = filenames[i:i+50]
        params = {
            "action": "query", "titles": "|".join(batch),
            "prop": "imageinfo", "iiprop": "url", "format": "json",
        }
        try:
            r = requests.get(api, params=params, headers=HEADERS, timeout=20)
            for page in r.json().get("query", {}).get("pages", {}).values():
                info = page.get("imageinfo", [])
                if info and info[0].get("url"):
                    result[page.get("title", "")] = info[0]["url"]
        except Exception as e:
            print(f"  Batch URL error: {e}")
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


def scrape_wikimedia(target=8000):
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
    print(f"  Wikimedia Scraper  |  Target: {target}  |  Threads: {WORKERS}")
    print(f"{'='*60}\n")

    for category in WIKIMEDIA_CATEGORIES:
        if total_downloaded >= target:
            break

        cat_dir = os.path.join(OUTPUT_DIR, category)
        Path(cat_dir).mkdir(parents=True, exist_ok=True)

        filenames = get_all_files_in_category(category, max_files=800)
        if not filenames:
            print(f"  [{category}] — no files found")
            continue

        url_map = get_image_urls_batch(filenames)
        print(f"  [{category}] {len(filenames)} files → {len(url_map)} URLs", end="", flush=True)

        tasks = []
        for fname, img_url in url_map.items():
            safe = os.path.splitext(
                fname.replace("File:", "").replace("/", "_").replace(" ", "_")
            )[0][:100]
            tasks.append((img_url, os.path.join(cat_dir, safe), img_url, category))

        cat_count = 0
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
                    "source": "wikimedia", "url": img_url,
                    "hash": img_hash, "width": w, "height": h,
                })
                meta_file.flush()
                total_downloaded += 1
                cat_count += 1

        print(f"  →  saved {cat_count}  |  total {total_downloaded}")

    meta_file.close()
    print(f"\n  Wikimedia done — {total_downloaded} images\n")
    return total_downloaded


if __name__ == "__main__":
    scrape_wikimedia(target=8000)
