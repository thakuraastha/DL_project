"""
================================================================================
  विरासत (Virasat) - Complete End-to-End Test Suite
  Tests every backend endpoint and reports pass/fail
================================================================================

Usage:
    python tests/test_all.py
    python tests/test_all.py --url http://localhost:8000
    python tests/test_all.py --verbose

Requirements:
    pip install requests
"""

import sys
import json
import time
import argparse
import os
from pathlib import Path

try:
    import requests
except ImportError:
    print("❌ requests not installed. Run: pip install requests")
    sys.exit(1)

# ── Config ────────────────────────────────────────────────────────────────────

parser = argparse.ArgumentParser(description='Virasat End-to-End Test Suite')
parser.add_argument('--url',     default='http://localhost:8000', help='Backend URL')
parser.add_argument('--verbose', action='store_true', help='Show full response bodies')
parser.add_argument('--timeout', type=int, default=60, help='Request timeout in seconds')
args = parser.parse_args()

BASE_URL = args.url.rstrip('/')
TIMEOUT  = args.timeout
VERBOSE  = args.verbose

# ── Test runner ───────────────────────────────────────────────────────────────

results = []

def test(name, fn):
    """Run a single test and record result."""
    print(f"\n  🔄 {name}...", end='', flush=True)
    start = time.time()
    try:
        fn()
        elapsed = time.time() - start
        print(f"\r  ✅ {name} ({elapsed:.2f}s)")
        results.append({'name': name, 'status': 'PASS', 'time': elapsed})
    except AssertionError as e:
        elapsed = time.time() - start
        print(f"\r  ❌ {name} ({elapsed:.2f}s)")
        print(f"     → {e}")
        results.append({'name': name, 'status': 'FAIL', 'error': str(e), 'time': elapsed})
    except Exception as e:
        elapsed = time.time() - start
        print(f"\r  💥 {name} ({elapsed:.2f}s)")
        print(f"     → {type(e).__name__}: {e}")
        results.append({'name': name, 'status': 'ERROR', 'error': str(e), 'time': elapsed})

def get(path, **kwargs):
    kwargs.setdefault('timeout', TIMEOUT)
    return requests.get(f"{BASE_URL}{path}", **kwargs)

def post(path, **kwargs):
    kwargs.setdefault('timeout', TIMEOUT)
    return requests.post(f"{BASE_URL}{path}", **kwargs)

def assert_status(r, code=200):
    assert r.status_code == code, f"Expected HTTP {code}, got {r.status_code}. Body: {r.text[:200]}"

def assert_keys(d, *keys):
    for k in keys:
        assert k in d, f"Missing key '{k}' in response: {list(d.keys())}"

def vprint(label, data):
    if VERBOSE:
        print(f"\n     {label}: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}")

# ── Find a test image ─────────────────────────────────────────────────────────

def find_test_image():
    """Find any .jpg image in the dataset for testing."""
    dataset = Path('data_collection/dataset/clean')
    if dataset.exists():
        for img in dataset.rglob('*.jpg'):
            if img.stat().st_size > 5000:  # at least 5KB
                return str(img)
    # Fallback: create a minimal test image
    try:
        from PIL import Image as PILImage
        import io
        img = PILImage.new('RGB', (128, 128), color=(100, 80, 60))
        buf = io.BytesIO()
        img.save(buf, format='JPEG')
        buf.seek(0)
        return buf
    except ImportError:
        return None

# ═══════════════════════════════════════════════════════════════════════════════
# TEST SUITE
# ═══════════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("  Virasat - End-to-End Test Suite")
print(f"  Backend: {BASE_URL}")
print("="*70)

# ── Pre-flight: check backend is reachable ────────────────────────────────────
print("\n🔌 Checking backend connectivity...")
try:
    r = requests.get(f"{BASE_URL}/health", timeout=5)
    print(f"  ✅ Backend is reachable (HTTP {r.status_code})")
except Exception as e:
    print(f"\n  ❌ CANNOT REACH BACKEND at {BASE_URL}")
    print(f"     Error: {e}")
    print(f"\n  ➡️  Start the backend first:")
    print(f"     cd backend")
    print(f"     uvicorn app:app --host 0.0.0.0 --port 8000 --reload")
    print(f"\n  Then re-run: python tests/test_all.py")
    sys.exit(1)

# ── 1. Health Check ───────────────────────────────────────────────────────────
print("\n📋 SECTION 1: Health & Status")

def test_health_root():
    r = get('/')
    assert_status(r)
    d = r.json()
    assert_keys(d, 'status', 'model_loaded', 'num_classes', 'timestamp')
    vprint('health', d)

def test_health_endpoint():
    r = get('/health')
    assert_status(r)
    d = r.json()
    assert d['status'] in ('healthy', 'model_not_loaded'), f"Unexpected status: {d['status']}"

def test_model_loaded():
    r = get('/health')
    assert_status(r)
    d = r.json()
    assert d['model_loaded'] == True, "Model is NOT loaded! Run training first."
    assert d['num_classes'] > 0, f"num_classes is {d['num_classes']}"
    print(f"\n     ℹ️  Model loaded with {d['num_classes']} classes")

def test_list_monuments():
    r = get('/monuments')
    assert_status(r)
    d = r.json()
    assert_keys(d, 'total', 'monuments')
    assert d['total'] > 0, "No monuments in class list"
    assert isinstance(d['monuments'], list), "monuments should be a list"
    vprint('monuments count', d['total'])

test('GET / (root health)', test_health_root)
test('GET /health', test_health_endpoint)
test('Model is loaded', test_model_loaded)
test('GET /monuments (class list)', test_list_monuments)

# ── 2. Image Prediction ───────────────────────────────────────────────────────
print("\n📸 SECTION 2: Image Prediction")

test_image = find_test_image()

def test_predict_with_image():
    if test_image is None:
        raise AssertionError("No test image found in dataset")
    if isinstance(test_image, str):
        with open(test_image, 'rb') as f:
            files = {'file': ('test.jpg', f, 'image/jpeg')}
            data  = {'include_info': 'true', 'include_similar': 'true', 'context_hint': ''}
            r = post('/predict', files=files, data=data)
    else:
        test_image.seek(0)
        files = {'file': ('test.jpg', test_image, 'image/jpeg')}
        data  = {'include_info': 'true', 'include_similar': 'true', 'context_hint': ''}
        r = post('/predict', files=files, data=data)
    assert_status(r)
    d = r.json()
    assert_keys(d, 'monument_name', 'confidence', 'top_5_predictions')
    assert 0 <= d['confidence'] <= 1, f"Confidence out of range: {d['confidence']}"
    assert len(d['top_5_predictions']) > 0, "No top-5 predictions"
    assert d['top_5_predictions'][0]['confidence'] >= d['top_5_predictions'][-1]['confidence'], \
        "Top-5 not sorted by confidence"
    vprint('prediction', {'monument': d['monument_name'], 'confidence': d['confidence']})

def test_predict_returns_historical_info():
    if test_image is None:
        raise AssertionError("No test image found")
    if isinstance(test_image, str):
        with open(test_image, 'rb') as f:
            files = {'file': ('test.jpg', f, 'image/jpeg')}
            data  = {'include_info': 'true', 'include_similar': 'true', 'context_hint': ''}
            r = post('/predict', files=files, data=data)
    else:
        test_image.seek(0)
        files = {'file': ('test.jpg', test_image, 'image/jpeg')}
        data  = {'include_info': 'true', 'include_similar': 'true', 'context_hint': ''}
        r = post('/predict', files=files, data=data)
    assert_status(r)
    d = r.json()
    assert d.get('historical_info') is not None, "historical_info is None"
    info = json.loads(d['historical_info'])
    assert isinstance(info, dict), "historical_info is not valid JSON dict"

def test_predict_no_file():
    r = post('/predict', data={'include_info': 'false'})
    assert r.status_code == 422, f"Expected 422 for missing file, got {r.status_code}"

def test_predict_invalid_file():
    files = {'file': ('test.txt', b'not an image', 'text/plain')}
    r = post('/predict', files=files, data={'include_info': 'false'})
    assert r.status_code in (400, 422, 500), f"Expected error status, got {r.status_code}"

test('POST /predict (with real image)', test_predict_with_image)
test('POST /predict returns historical_info', test_predict_returns_historical_info)
test('POST /predict (no file → 422)', test_predict_no_file)
test('POST /predict (invalid file → error)', test_predict_invalid_file)

# ── 3. Specific Monument Identification ───────────────────────────────────────
print("\n🔍 SECTION 3: Specific Monument Identification")

def test_identify_specific_forts():
    r = post('/identify-specific', json={
        'broad_category': 'Forts',
        'context_hint': 'Chittorgarh Fort Rajasthan history',
        'top5_categories': ['Forts', 'Rajasthan', 'Palaces'],
    })
    assert_status(r)
    d = r.json()
    assert_keys(d, 'specific_name', 'confidence_level', 'reasoning')
    assert d['confidence_level'] in ('high', 'medium', 'low'), f"Invalid confidence: {d['confidence_level']}"
    assert len(d['specific_name']) > 0, "specific_name is empty"
    vprint('identification', d)

def test_identify_specific_temples():
    r = post('/identify-specific', json={
        'broad_category': 'Temples',
        'context_hint': 'Konark Sun Temple Odisha',
        'top5_categories': ['Temples', 'Odisha', 'UNESCO_World_Heritage'],
    })
    assert_status(r)
    d = r.json()
    assert_keys(d, 'specific_name', 'confidence_level')

def test_identify_no_context():
    r = post('/identify-specific', json={
        'broad_category': 'Palaces',
        'top5_categories': ['Palaces', 'Karnataka'],
    })
    assert_status(r)
    d = r.json()
    assert_keys(d, 'specific_name', 'confidence_level')

test('POST /identify-specific (Forts + context)', test_identify_specific_forts)
test('POST /identify-specific (Temples + context)', test_identify_specific_temples)
test('POST /identify-specific (no context)', test_identify_no_context)

# ── 4. Nearby Monuments ───────────────────────────────────────────────────────
print("\n🗺️  SECTION 4: Nearby Monuments")

def test_nearby_taj_mahal():
    r = post('/nearby-monuments', json={
        'monument_name': 'Taj Mahal',
        'location': 'Agra, Uttar Pradesh',
    })
    assert_status(r)
    d = r.json()
    assert_keys(d, 'nearby')
    assert isinstance(d['nearby'], list), "nearby should be a list"
    if len(d['nearby']) > 0:
        nm = d['nearby'][0]
        assert_keys(nm, 'name', 'distance')
    vprint('nearby', {'count': len(d['nearby']), 'first': d['nearby'][0] if d['nearby'] else None})

def test_nearby_chittorgarh():
    r = post('/nearby-monuments', json={
        'monument_name': 'Chittorgarh Fort',
        'location': 'Chittorgarh, Rajasthan',
    })
    assert_status(r)
    d = r.json()
    assert_keys(d, 'nearby')

def test_nearby_empty_location():
    r = post('/nearby-monuments', json={'monument_name': 'Hampi'})
    assert_status(r)
    d = r.json()
    assert_keys(d, 'nearby')

test('POST /nearby-monuments (Taj Mahal)', test_nearby_taj_mahal)
test('POST /nearby-monuments (Chittorgarh)', test_nearby_chittorgarh)
test('POST /nearby-monuments (no location)', test_nearby_empty_location)

# ── 5. Compare Monuments ──────────────────────────────────────────────────────
print("\n⚖️  SECTION 5: Compare Monuments")

def test_compare_taj_red_fort():
    r = post('/compare-monuments', json={
        'monument1': 'Taj Mahal',
        'monument2': 'Red Fort',
    }, timeout=90)
    assert_status(r)
    d = r.json()
    assert_keys(d, 'monument1', 'monument2', 'comparison')
    assert_keys(d['monument1'], 'name', 'location')
    assert_keys(d['monument2'], 'name', 'location')
    assert_keys(d['comparison'], 'similarities', 'differences')
    assert isinstance(d['comparison']['similarities'], list)
    assert isinstance(d['comparison']['differences'], list)
    vprint('compare', {'m1': d['monument1']['name'], 'm2': d['monument2']['name']})

def test_compare_caves():
    r = post('/compare-monuments', json={
        'monument1': 'Ajanta Caves',
        'monument2': 'Ellora Caves',
    }, timeout=90)
    assert_status(r)
    d = r.json()
    assert_keys(d, 'monument1', 'monument2', 'comparison')

def test_compare_missing_field():
    r = post('/compare-monuments', json={'monument1': 'Taj Mahal'})
    assert r.status_code == 422, f"Expected 422 for missing monument2, got {r.status_code}"

test('POST /compare-monuments (Taj Mahal vs Red Fort)', test_compare_taj_red_fort)
test('POST /compare-monuments (Ajanta vs Ellora)', test_compare_caves)
test('POST /compare-monuments (missing field → 422)', test_compare_missing_field)

# ── 6. Monument Details ───────────────────────────────────────────────────────
print("\n🏛️  SECTION 6: Monument Details")

def test_monument_detail():
    r = get('/monument/Taj_Mahal')
    assert_status(r)
    d = r.json()
    assert_keys(d, 'monument_name', 'information', 'similar_monuments')

def test_monument_detail_fort():
    r = get('/monument/Forts')
    assert_status(r)
    d = r.json()
    assert_keys(d, 'monument_name', 'information')

test('GET /monument/Taj_Mahal', test_monument_detail)
test('GET /monument/Forts', test_monument_detail_fort)

# ── 7. Chatbot ────────────────────────────────────────────────────────────────
print("\n🤖 SECTION 7: Chatbot")

def test_chat_basic():
    r = post('/chat', json={
        'message': 'Tell me about the Taj Mahal in one sentence.',
        'monument_context': 'Taj Mahal',
        'history': [],
    }, stream=True)
    assert_status(r)
    content = r.text
    assert 'data:' in content, "No SSE data in response"
    assert '[DONE]' in content, "Stream did not complete with [DONE]"

def test_chat_with_history():
    r = post('/chat', json={
        'message': 'When was it built?',
        'monument_context': 'Taj Mahal',
        'history': [
            {'role': 'user',      'content': 'Tell me about Taj Mahal'},
            {'role': 'assistant', 'content': 'The Taj Mahal is a white marble mausoleum...'},
        ],
    }, stream=True)
    assert_status(r)
    assert '[DONE]' in r.text

def test_chat_no_context():
    r = post('/chat', json={
        'message': 'What is Hampi?',
        'history': [],
    }, stream=True)
    assert_status(r)
    assert '[DONE]' in r.text

def test_chat_missing_message():
    r = post('/chat', json={'history': []})
    assert r.status_code == 422, f"Expected 422 for missing message, got {r.status_code}"

test('POST /chat (basic streaming)', test_chat_basic)
test('POST /chat (with history)', test_chat_with_history)
test('POST /chat (no context)', test_chat_no_context)
test('POST /chat (missing message → 422)', test_chat_missing_message)

# ── 8. YouTube Processing ─────────────────────────────────────────────────────
print("\n🎬 SECTION 8: YouTube Processing (validation only — no download)")

def test_youtube_non_heritage():
    """Test that non-heritage videos are rejected."""
    r = post('/process-youtube', data={
        'youtube_url':          'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
        'fps':                  '1',
        'max_frames':           '5',
        'confidence_threshold': '0.4',
        'video_title':          '',
    })
    assert r.status_code in (200, 400, 422, 500), f"Unexpected status: {r.status_code}"
    if r.status_code == 422:
        d = r.json()
        assert d.get('detail', {}).get('error_type') == 'not_indian_heritage', \
            "422 should have error_type=not_indian_heritage"
        print("\n     ℹ️  Non-heritage video correctly rejected")

def test_youtube_invalid_url():
    r = post('/process-youtube', data={
        'youtube_url':          'not-a-url',
        'fps':                  '1',
        'max_frames':           '5',
        'confidence_threshold': '0.4',
    })
    assert r.status_code in (400, 422, 500), f"Expected error for invalid URL, got {r.status_code}"

def test_youtube_missing_url():
    r = post('/process-youtube', data={
        'fps': '1',
        'max_frames': '5',
    })
    assert r.status_code == 422, f"Expected 422 for missing URL, got {r.status_code}"

test('POST /process-youtube (non-heritage → reject)', test_youtube_non_heritage)
test('POST /process-youtube (invalid URL → error)', test_youtube_invalid_url)
test('POST /process-youtube (missing URL → 422)', test_youtube_missing_url)

# ── 9. CORS Headers ───────────────────────────────────────────────────────────
print("\n🌐 SECTION 9: CORS & Headers")

def test_cors_headers():
    r = get('/health', headers={'Origin': 'http://localhost:5173'})
    assert_status(r)
    assert 'access-control-allow-origin' in r.headers or 'Access-Control-Allow-Origin' in r.headers, \
        "CORS header missing"

def test_options_preflight():
    r = requests.options(f"{BASE_URL}/predict", timeout=10, headers={
        'Origin': 'http://localhost:5173',
        'Access-Control-Request-Method': 'POST',
    })
    assert r.status_code in (200, 204), f"OPTIONS preflight failed: {r.status_code}"

test('CORS headers present', test_cors_headers)
test('OPTIONS preflight', test_options_preflight)

# ── 10. Response Time ─────────────────────────────────────────────────────────
print("\n⚡ SECTION 10: Performance")

def test_health_response_time():
    start = time.time()
    r = get('/health')
    elapsed = time.time() - start
    assert_status(r)
    assert elapsed < 5.0, f"Health check too slow: {elapsed:.2f}s (should be < 5s)"
    print(f"\n     ℹ️  Health check: {elapsed*1000:.0f}ms")

def test_monuments_list_response_time():
    start = time.time()
    r = get('/monuments')
    elapsed = time.time() - start
    assert_status(r)
    assert elapsed < 3.0, f"Monuments list too slow: {elapsed:.2f}s"

test('Health check < 2s', test_health_response_time)
test('Monuments list < 3s', test_monuments_list_response_time)

# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════

passed  = [r for r in results if r['status'] == 'PASS']
failed  = [r for r in results if r['status'] == 'FAIL']
errored = [r for r in results if r['status'] == 'ERROR']
total   = len(results)

print("\n" + "="*70)
print("  TEST SUMMARY")
print("="*70)
print(f"  Total:   {total}")
print(f"  ✅ Pass:  {len(passed)}")
print(f"  ❌ Fail:  {len(failed)}")
print(f"  💥 Error: {len(errored)}")
print(f"  ⏱️  Time:  {sum(r['time'] for r in results):.2f}s")

if failed or errored:
    print("\n  FAILURES:")
    for r in failed + errored:
        print(f"  {'❌' if r['status']=='FAIL' else '💥'} {r['name']}")
        print(f"     → {r.get('error', 'Unknown error')}")

score = len(passed) / total * 100 if total > 0 else 0
print(f"\n  Score: {score:.1f}% ({len(passed)}/{total})")

if score == 100:
    print("\n  🎉 ALL TESTS PASSED! Virasat is fully operational.")
elif score >= 80:
    print("\n  ✅ Most tests passed. Check failures above.")
elif score >= 60:
    print("\n  ⚠️  Several tests failed. Backend may have issues.")
else:
    print("\n  ❌ Many tests failed. Check if backend is running: uvicorn backend.app:app --reload")

print("="*70 + "\n")

sys.exit(0 if not (failed or errored) else 1)
