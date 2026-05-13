"""Deep test Openverse and Flickr"""
import requests, re, json

HEADERS = {"User-Agent": "Mozilla/5.0 Chrome/122.0.0.0 Safari/537.36"}

print("="*50)
print("TEST: Openverse API (Creative Commons)")
print("="*50)
try:
    r = requests.get(
        "https://api.openverse.org/v1/images/",
        params={"q": "taj mahal india", "page_size": 20, "page": 1},
        headers=HEADERS, timeout=15
    )
    print(f"Status: {r.status_code}")
    data = r.json()
    results = data.get("results", [])
    print(f"Results returned: {len(results)}")
    print(f"Total available: {data.get('count', 0)}")
    if results:
        url = results[0].get("url", "")
        print(f"Sample URL: {url[:80]}")
        r2 = requests.get(url, headers=HEADERS, timeout=15)
        print(f"Download: status={r2.status_code}, size={len(r2.content)} bytes")
        print(">>> OPENVERSE WORKS")
except Exception as e:
    print(f"ERROR: {e}")

print()
print("="*50)
print("TEST: Openverse — Indian heritage queries")
print("="*50)
queries = ["hampi india", "red fort delhi", "golden temple amritsar", "varanasi ghat"]
for q in queries:
    try:
        r = requests.get(
            "https://api.openverse.org/v1/images/",
            params={"q": q, "page_size": 10},
            headers=HEADERS, timeout=10
        )
        data = r.json()
        count = data.get("count", 0)
        print(f"  '{q}' → {count} total images available")
    except Exception as e:
        print(f"  '{q}' → ERROR: {e}")
