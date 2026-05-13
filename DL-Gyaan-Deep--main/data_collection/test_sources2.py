"""Test alternative sources that don't block"""
import requests, re
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

tests = [
    ("Flickr", "https://www.flickr.com/search/?text=taj+mahal+india+monument"),
    ("Pexels", "https://www.pexels.com/search/taj%20mahal/"),
    ("Wikimedia_direct", "https://commons.wikimedia.org/w/index.php?title=Special:Search&search=taj+mahal&ns6=1"),
    ("500px", "https://500px.com/search?q=taj+mahal+india&type=photos"),
    ("Openverse", "https://api.openverse.org/v1/images/?q=taj+mahal+india&license_type=commercial,modification&page_size=20"),
]

for name, url in tests:
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        print(f"{name:<20} status={r.status_code}  size={len(r.text)} chars")
        if r.status_code == 200:
            # Check for image URLs
            imgs = re.findall(r'https?://[^\s"\'<>]+\.(?:jpg|jpeg|png)', r.text)
            external = [u for u in imgs if name.lower().split("_")[0] not in u.lower() or "cdn" in u.lower()]
            print(f"  Image URLs found: {len(imgs)}  |  External CDN: {len(external)}")
            if external:
                print(f"  Sample: {external[0][:80]}")
    except Exception as e:
        print(f"{name:<20} ERROR: {e}")
    print()
