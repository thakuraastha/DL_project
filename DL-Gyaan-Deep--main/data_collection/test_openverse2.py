"""Test Openverse with full browser headers to bypass Cloudflare"""
import os
import requests

API_KEY = os.getenv('OPENVERSE_API_KEY', '')
BASE    = "https://api.openverse.org/v1/images/"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": "https://openverse.org/",
    "Origin": "https://openverse.org",
    "sec-ch-ua": '"Chromium";v="122", "Not(A:Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}

print("Test: Full browser headers + Bearer token")
r = requests.get(BASE, params={"q": "taj mahal", "page_size": 5},
    headers=HEADERS, timeout=15)
print(f"Status: {r.status_code}")
if r.status_code == 200:
    d = r.json()
    print(f"Count: {d.get('count')}, Results: {len(d.get('results',[]))}")
    if d.get('results'):
        print(f"First URL: {d['results'][0].get('url','')[:80]}")
        print(">>> WORKS!")
else:
    print(f"Response: {r.text[:300]}")
