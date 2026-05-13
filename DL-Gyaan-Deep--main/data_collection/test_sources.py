"""Quick test for Unsplash and Pixabay"""
import requests, re
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

print("="*50)
print("TEST 1: Unsplash")
print("="*50)
try:
    r = requests.get("https://unsplash.com/s/photos/taj-mahal-india", headers=HEADERS, timeout=15)
    print(f"Status: {r.status_code}")
    soup = BeautifulSoup(r.text, "html.parser")
    imgs = soup.find_all("img")
    print(f"Total img tags: {len(imgs)}")
    found = re.findall(r"https://images\.unsplash\.com/photo-[^\s\"'\\?]+", r.text)
    print(f"CDN URLs found: {len(found)}")
    if found:
        print(f"Sample URL: {found[0][:80]}")
        # Try downloading
        r2 = requests.get(found[0] + "?w=400&q=80&fm=jpg", headers=HEADERS, timeout=15)
        print(f"Download test: status={r2.status_code}, size={len(r2.content)} bytes")
    else:
        print("NO URLs found — checking srcset")
        for img in imgs[:5]:
            print(f"  img src: {str(img.get('src',''))[:80]}")
            print(f"  img srcset: {str(img.get('srcset',''))[:80]}")
except Exception as e:
    print(f"ERROR: {e}")

print()
print("="*50)
print("TEST 2: Pixabay")
print("="*50)
try:
    r = requests.get("https://pixabay.com/images/search/taj-mahal/", headers=HEADERS, timeout=15)
    print(f"Status: {r.status_code}")
    soup = BeautifulSoup(r.text, "html.parser")
    found = re.findall(r"https://cdn\.pixabay\.com/photo/[^\s\"'\\]+\.jpg", r.text)
    print(f"CDN URLs found: {len(found)}")
    if found:
        print(f"Sample URL: {found[0][:80]}")
        r2 = requests.get(found[0], headers=HEADERS, timeout=15)
        print(f"Download test: status={r2.status_code}, size={len(r2.content)} bytes")
    else:
        print("NO URLs found — checking img tags")
        for img in soup.find_all("img")[:5]:
            print(f"  src: {str(img.get('src',''))[:80]}")
            print(f"  data-src: {str(img.get('data-src',''))[:80]}")
except Exception as e:
    print(f"ERROR: {e}")

print()
print("Tests complete.")
