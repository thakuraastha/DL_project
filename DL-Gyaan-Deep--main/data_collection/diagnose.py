"""
Diagnose all 4 scrapers — run this and paste the output
"""
import requests, re, json
from bs4 import BeautifulSoup

HEADERS_WIKI = {"User-Agent": "BharatDrishti-DataCollector/1.0 (educational research)"}
HEADERS_BROWSER = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

print("="*60)
print("DIAGNOSE 1: Wikimedia — can we download an image?")
print("="*60)
try:
    # Get one image URL
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={
        "action": "query", "list": "categorymembers",
        "cmtitle": "Category:Forts_in_India", "cmtype": "file",
        "cmlimit": 3, "format": "json"
    }, headers=HEADERS_WIKI, timeout=15)
    members = r.json().get("query", {}).get("categorymembers", [])
    print(f"  Category members found: {len(members)}")
    if members:
        fname = members[0]["title"]
        print(f"  First file: {fname}")
        # Get URL
        r2 = requests.get("https://commons.wikimedia.org/w/api.php", params={
            "action": "query", "titles": fname,
            "prop": "imageinfo", "iiprop": "url", "format": "json"
        }, headers=HEADERS_WIKI, timeout=15)
        for page in r2.json().get("query", {}).get("pages", {}).values():
            info = page.get("imageinfo", [])
            if info:
                img_url = info[0]["url"]
                print(f"  Image URL: {img_url[:80]}")
                r3 = requests.get(img_url, headers=HEADERS_WIKI, timeout=20)
                print(f"  Download status: {r3.status_code}, size: {len(r3.content)} bytes")
                if r3.status_code == 200:
                    print("  >>> WIKIMEDIA WORKS OK")
                else:
                    print("  >>> WIKIMEDIA DOWNLOAD FAILED")
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("="*60)
print("DIAGNOSE 2: Bing — how many URLs are we getting?")
print("="*60)
try:
    query = "Taj Mahal India monument"
    url = f"https://www.bing.com/images/search?q={requests.utils.quote(query)}&count=50"
    r = requests.get(url, headers=HEADERS_BROWSER, timeout=15)
    soup = BeautifulSoup(r.text, "html.parser")
    urls = []
    for tag in soup.find_all("a", {"class": "iusc"}):
        m = tag.get("m", "")
        try:
            u = json.loads(m).get("murl", "")
            if u.startswith("http"): urls.append(u)
        except:
            match = re.search(r'"murl":"(https?://[^"]+)"', m)
            if match: urls.append(match.group(1))
    print(f"  URLs found via iusc: {len(urls)}")
    # Try downloading first one
    if urls:
        r2 = requests.get(urls[0], headers=HEADERS_BROWSER, timeout=15)
        print(f"  First URL download: status={r2.status_code}, size={len(r2.content)} bytes")
        print(f"  Content-Type: {r2.headers.get('Content-Type','unknown')}")
    else:
        print("  NO URLs found — Bing HTML structure may have changed")
        # Show what classes exist
        all_classes = set()
        for tag in soup.find_all(True):
            for c in tag.get("class", []):
                all_classes.add(c)
        bing_classes = [c for c in all_classes if any(x in c for x in ["img","iusc","mimg","imgpt"])]
        print(f"  Image-related classes found: {bing_classes[:10]}")
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("="*60)
print("DIAGNOSE 3: DuckDuckGo — token + image fetch")
print("="*60)
try:
    query = "Taj Mahal India monument"
    r = requests.get("https://duckduckgo.com/", params={"q": query}, headers=HEADERS_BROWSER, timeout=15)
    print(f"  DDG homepage status: {r.status_code}")
    vqd = None
    for pattern in [r'vqd=([\d-]+)', r'"vqd":"([^"]+)"', r"vqd='([^']+)'"]:
        m = re.search(pattern, r.text)
        if m:
            vqd = m.group(1)
            print(f"  Token found (pattern: {pattern}): {vqd[:20]}")
            break
    if not vqd:
        print("  NO TOKEN FOUND — DDG blocking token extraction")
        print(f"  Response length: {len(r.text)} chars")
    else:
        params = {"l":"us-en","o":"json","q":query,"vqd":vqd,"f":",,,,,","p":"1"}
        r2 = requests.get("https://duckduckgo.com/i.js", params=params, headers=HEADERS_BROWSER, timeout=15)
        print(f"  Image API status: {r2.status_code}")
        try:
            results = r2.json().get("results", [])
            print(f"  Images returned: {len(results)}")
            if results:
                print(f"  First image URL: {results[0].get('image','')[:80]}")
                print("  >>> DUCKDUCKGO WORKS OK")
        except:
            print(f"  JSON parse failed. Response: {r2.text[:200]}")
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("="*60)
print("DIAGNOSE 4: Wikipedia batch URL resolution")
print("="*60)
try:
    r = requests.get("https://en.wikipedia.org/w/api.php", params={
        "action": "query", "titles": "Taj Mahal",
        "prop": "images", "imlimit": 10, "format": "json"
    }, headers=HEADERS_WIKI, timeout=15)
    imgs = []
    for page in r.json().get("query",{}).get("pages",{}).values():
        for img in page.get("images",[]):
            t = img["title"]
            if t.lower().endswith((".jpg",".jpeg",".png")):
                imgs.append(t)
    print(f"  Images on Taj Mahal page: {len(imgs)}")
    if imgs:
        r2 = requests.get("https://en.wikipedia.org/w/api.php", params={
            "action": "query", "titles": "|".join(imgs[:5]),
            "prop": "imageinfo", "iiprop": "url", "format": "json"
        }, headers=HEADERS_WIKI, timeout=15)
        resolved = 0
        for page in r2.json().get("query",{}).get("pages",{}).values():
            if page.get("imageinfo"):
                resolved += 1
        print(f"  URLs resolved (batch): {resolved}/{min(5,len(imgs))}")
        print("  >>> WIKIPEDIA WORKS OK")
except Exception as e:
    print(f"  ERROR: {e}")

print("\nDiagnosis complete. Paste this output.")
