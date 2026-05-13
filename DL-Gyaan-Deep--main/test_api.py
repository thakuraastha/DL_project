"""
Quick API Test Script for Virasat Backend
Tests all endpoints to ensure they're working correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n" + "="*70)
    print("🏥 Testing Health Endpoint")
    print("="*70)
    try:
        response = requests.get(f"{BASE_URL}/health")
        data = response.json()
        print(f"✅ Status: {data['status']}")
        print(f"✅ Model Loaded: {data['model_loaded']}")
        print(f"✅ Number of Classes: {data['num_classes']}")
        print(f"✅ Timestamp: {data['timestamp']}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_monuments_list():
    """Test monuments list endpoint"""
    print("\n" + "="*70)
    print("📋 Testing Monuments List Endpoint")
    print("="*70)
    try:
        response = requests.get(f"{BASE_URL}/monuments")
        data = response.json()
        print(f"✅ Total Monuments: {data['total']}")
        print(f"✅ First 5 Categories:")
        for i, monument in enumerate(data['monuments'][:5], 1):
            print(f"   {i}. {monument}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_specific_identification():
    """Test specific monument identification"""
    print("\n" + "="*70)
    print("🔍 Testing Specific Monument Identification")
    print("="*70)
    try:
        payload = {
            "broad_category": "Monuments_and_Memorials",
            "context_hint": "War memorial in Delhi",
            "top5_categories": ["Monuments_and_Memorials", "Delhi", "Colonial_Heritage"]
        }
        response = requests.post(f"{BASE_URL}/identify-specific", json=payload)
        data = response.json()
        print(f"✅ Specific Monument: {data.get('specific_name', 'N/A')}")
        print(f"✅ Confidence Level: {data.get('confidence_level', 'N/A')}")
        print(f"✅ Location: {data.get('location', 'N/A')}")
        print(f"✅ Reasoning: {data.get('reasoning', 'N/A')}")
        if data.get('alternative_possibilities'):
            print(f"✅ Alternatives: {', '.join(data['alternative_possibilities'][:3])}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_monument_details():
    """Test monument details endpoint"""
    print("\n" + "="*70)
    print("📖 Testing Monument Details Endpoint")
    print("="*70)
    try:
        monument_name = "Taj_Mahal"
        response = requests.get(f"{BASE_URL}/monument/{monument_name}")
        data = response.json()
        print(f"✅ Monument: {data['monument_name']}")
        info = data.get('information', {})
        if info:
            print(f"✅ Location: {info.get('location', 'N/A')}")
            print(f"✅ Built Year: {info.get('built_year', 'N/A')}")
            print(f"✅ Architecture: {info.get('architecture_style', 'N/A')}")
        if data.get('similar_monuments'):
            print(f"✅ Similar Monuments: {', '.join(data['similar_monuments'][:3])}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_chat():
    """Test chat endpoint"""
    print("\n" + "="*70)
    print("💬 Testing Chat Endpoint")
    print("="*70)
    try:
        payload = {
            "message": "Tell me about the Taj Mahal in one sentence.",
            "monument_context": "Taj_Mahal",
            "history": []
        }
        response = requests.post(f"{BASE_URL}/chat", json=payload, stream=True)
        print("✅ Chat Response (streaming):")
        print("   ", end="")
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data_str = line_str[6:]
                    if data_str == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if 'content' in data:
                            print(data['content'], end="", flush=True)
                            full_response += data['content']
                    except:
                        pass
        print()
        return len(full_response) > 0
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("🎯 विरासत (Virasat) - API Testing Suite")
    print("="*70)
    print(f"Testing backend at: {BASE_URL}")
    
    tests = [
        ("Health Check", test_health),
        ("Monuments List", test_monuments_list),
        ("Specific Identification", test_specific_identification),
        ("Monument Details", test_monument_details),
        ("Chat Endpoint", test_chat),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("="*70)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend is working perfectly!")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
    
    print("="*70)
    print("\n🙏 जय भवानी, जय एकलिंग जी, जय मेवाड़")
    print("भारत माता की जय 🇮🇳\n")

if __name__ == "__main__":
    main()
