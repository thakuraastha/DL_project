"""
Quick debug script — tests one Wikimedia category end to end
and prints exactly where images are failing
"""

import requests
from io import BytesIO
from PIL import Image

HEADERS = {"User-Agent": "BharatDrishti-DataCollector/1.0 (educational research)"}

def get_category_images(category, limit=10):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query", "list": "categorymembers",
        "cmtitle": f"Category:{category}", "cmtype": "file",
        "cmlimit": limit, "format": "json",
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=20)
    members = r.json().get("query", {}).get("categorymembers", [])
    return [m["title"] for m in members if m["title"].lower().endswith((".jpg", ".jpeg", ".png"))]

def get_image_urls_batch(filenames):
    url = "https://commons.wikimedia.org/w/api.php"
    result = {}
    params = {
        "action": "query", "titles": "|".join(filenames[:50]),
        "prop": "imageinfo", "iiprop": "url", "format": "json",
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=20)
    for page in r.json().get("query", {}).get("pages", {}).values():
        info = page.get("imageinfo", [])
        if info and info[0].get("url"):
            result[page.get("title", "")] = info[0]["url"]
    return result

print("=== Testing Wikimedia: Forts_in_India ===\n")
filenames = get_category_images("Forts_in_India", limit=10)
print(f"Files found: {len(filenames)}")
for f in filenames[:3]:
    print(f"  {f}")

print("\nResolving URLs...")
url_map = get_image_urls_batch(filenames)
print(f"URLs resolved: {len(url_map)}")

print("\nTesting downloads (first 5):")
for title, img_url in list(url_map.items())[:5]:
    print(f"\n  URL: {img_url[:80]}")
    try:
        r = requests.get(img_url, headers=HEADERS, timeout=25)
        print(f"  Status: {r.status_code}  |  Size: {len(r.content)} bytes")
        if r.status_code == 200:
            try:
                img = Image.open(BytesIO(r.content))
                print(f"  Image mode: {img.mode}  |  Size: {img.size}")
                if img.mode != "RGB":
                    img = img.convert("RGB")
                print(f"  Convert to RGB: OK")
                print(f"  >>> WOULD SAVE SUCCESSFULLY ✓")
            except Exception as e:
                print(f"  PIL Error: {e}")
        else:
            print(f"  HTTP Error: {r.status_code}")
    except Exception as e:
        print(f"  Request Error: {e}")

print("\n=== Debug complete ===")
