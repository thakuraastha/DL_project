"""
============================================================================
विरासत (Virasat) - Comprehensive System Test
Tests all 7 phases of the project
============================================================================
"""

import os
import sys
import json
from pathlib import Path
import requests
from datetime import datetime

BASE_DIR = Path(__file__).parent

def print_header(text):
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)

def print_status(phase, status, message):
    icon = "✅" if status else "❌"
    print(f"{icon} Phase {phase}: {message}")

def test_phase_1():
    """Phase 1: Project Setup & Environment Configuration"""
    print_header("Phase 1: Project Setup & Environment Configuration ⚙️")
    
    checks = {
        "Project structure": BASE_DIR.exists(),
        "Virtual environment": Path("venv").exists() or Path(".venv").exists(),
        "Config file": (BASE_DIR / "config.py").exists(),
        ".env file": (BASE_DIR / ".env").exists(),
        "Backend directory": (BASE_DIR / "backend").exists(),
        "Frontend directory": (BASE_DIR / "frontend").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    return all(checks.values())

def test_phase_2():
    """Phase 2: Data Preprocessing & Analysis"""
    print_header("Phase 2: Data Preprocessing & Analysis 📊")
    
    dataset_path = BASE_DIR / "data_collection" / "dataset" / "clean"
    
    checks = {
        "Dataset exists": dataset_path.exists(),
        "Dataset has categories": len(list(dataset_path.iterdir())) > 0 if dataset_path.exists() else False,
        "Metadata file": (BASE_DIR / "logs" / "class_names.json").exists() or 
                        (BASE_DIR / "models" / "model_metadata.json").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    if dataset_path.exists():
        num_categories = len(list(dataset_path.iterdir()))
        print(f"  📊 Total categories: {num_categories}")
    
    return all(checks.values())

def test_phase_3():
    """Phase 3: Model Architecture & Training"""
    print_header("Phase 3: Model Architecture & Training 🧠")
    
    model_paths = [
        BASE_DIR / "models" / "virasat_final.keras",
        BASE_DIR / "checkpoints" / "virasat_best_model.keras",
        BASE_DIR / "checkpoints" / "virasat_best_model.h5",
    ]
    
    model_exists = any(p.exists() for p in model_paths)
    
    checks = {
        "Trained model exists": model_exists,
        "Training script": (BASE_DIR / "train_virasat.py").exists(),
        "Checkpoints directory": (BASE_DIR / "checkpoints").exists(),
        "Logs directory": (BASE_DIR / "logs").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    # Check training results
    results_file = BASE_DIR / "logs" / "final_test_results.json"
    if results_file.exists():
        with open(results_file) as f:
            results = json.load(f)
        print(f"  📈 Test Accuracy: {results.get('test_accuracy', 0)*100:.2f}%")
        print(f"  📈 Test Top-5 Accuracy: {results.get('test_top5_accuracy', 0)*100:.2f}%")
    
    return all(checks.values())

def test_phase_4():
    """Phase 4: Model Evaluation & Testing"""
    print_header("Phase 4: Model Evaluation & Testing 📈")
    
    checks = {
        "Test results": (BASE_DIR / "logs" / "final_test_results.json").exists(),
        "Model metadata": (BASE_DIR / "models" / "model_metadata.json").exists(),
        "Training history": (BASE_DIR / "logs" / "phase2_history.csv").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    return all(checks.values())

def test_phase_5():
    """Phase 5: Backend API Development"""
    print_header("Phase 5: Backend API Development 🔧")
    
    checks = {
        "Backend app.py": (BASE_DIR / "backend" / "app.py").exists(),
        "YouTube processor": (BASE_DIR / "backend" / "youtube_processor.py").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    # Try to connect to backend
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ Backend server running")
            print(f"  📊 Model loaded: {data.get('model_loaded', False)}")
            print(f"  📊 Number of classes: {data.get('num_classes', 0)}")
            checks["Backend server running"] = True
        else:
            print(f"  ❌ Backend server not responding (status: {response.status_code})")
            checks["Backend server running"] = False
    except requests.exceptions.RequestException:
        print(f"  ⚠️  Backend server not running (start with: python backend/app.py)")
        checks["Backend server running"] = False
    
    return all(checks.values())

def test_phase_6():
    """Phase 6: Frontend Development"""
    print_header("Phase 6: Frontend Development 🎨")
    
    frontend_dir = BASE_DIR / "frontend"
    
    checks = {
        "Frontend directory": frontend_dir.exists(),
        "package.json": (frontend_dir / "package.json").exists(),
        "vite.config.js": (frontend_dir / "vite.config.js").exists(),
        "tailwind.config.js": (frontend_dir / "tailwind.config.js").exists(),
        "src/App.jsx": (frontend_dir / "src" / "App.jsx").exists(),
        "Components exist": (frontend_dir / "src" / "components").exists(),
    }
    
    for check, result in checks.items():
        print(f"  {'✅' if result else '❌'} {check}")
    
    # Check if frontend is running
    try:
        response = requests.get("http://localhost:3000", timeout=2)
        if response.status_code == 200:
            print(f"  ✅ Frontend server running")
            checks["Frontend server running"] = True
        else:
            print(f"  ❌ Frontend server not responding")
            checks["Frontend server running"] = False
    except requests.exceptions.RequestException:
        print(f"  ⚠️  Frontend server not running (start with: cd frontend && npm run dev)")
        checks["Frontend server running"] = False
    
    return all(checks.values())

def test_phase_7():
    """Phase 7: Integration & Testing"""
    print_header("Phase 7: Integration & Testing ✅")
    
    all_passed = True
    
    # Test backend endpoints
    print("\n  Testing Backend Endpoints:")
    
    endpoints = [
        ("GET", "/health", None),
        ("GET", "/monuments", None),
    ]
    
    for method, endpoint, data in endpoints:
        try:
            url = f"http://localhost:8000{endpoint}"
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, json=data, timeout=5)
            
            if response.status_code == 200:
                print(f"    ✅ {method} {endpoint}")
            else:
                print(f"    ❌ {method} {endpoint} (status: {response.status_code})")
                all_passed = False
        except Exception as e:
            print(f"    ❌ {method} {endpoint} (error: {str(e)[:50]})")
            all_passed = False
    
    # Test frontend-backend integration
    print("\n  Testing Frontend-Backend Integration:")
    try:
        # Check if frontend can reach backend through proxy
        response = requests.get("http://localhost:3000", timeout=2)
        if response.status_code == 200:
            print(f"    ✅ Frontend accessible")
        else:
            print(f"    ❌ Frontend not accessible")
            all_passed = False
    except:
        print(f"    ⚠️  Frontend not running")
        all_passed = False
    
    return all_passed

def main():
    print_header("विरासत (Virasat) - Comprehensive System Test")
    print(f"  Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # Run all phase tests
    results["Phase 1"] = test_phase_1()
    results["Phase 2"] = test_phase_2()
    results["Phase 3"] = test_phase_3()
    results["Phase 4"] = test_phase_4()
    results["Phase 5"] = test_phase_5()
    results["Phase 6"] = test_phase_6()
    results["Phase 7"] = test_phase_7()
    
    # Summary
    print_header("Test Summary")
    
    for phase, passed in results.items():
        icon = "✅" if passed else "❌"
        status = "PASSED" if passed else "FAILED"
        print(f"  {icon} {phase}: {status}")
    
    total_passed = sum(results.values())
    total_phases = len(results)
    
    print(f"\n  Total: {total_passed}/{total_phases} phases passed")
    
    if all(results.values()):
        print("\n  🎉 ALL PHASES PASSED! System is fully operational!")
        print("\n  Next steps:")
        print("    1. Open http://localhost:3000 in your browser")
        print("    2. Upload an image or paste a YouTube URL")
        print("    3. Explore Indian heritage monuments!")
    else:
        print("\n  ⚠️  Some phases failed. Please check the errors above.")
        if not results["Phase 5"] or not results["Phase 6"]:
            print("\n  To start the servers:")
            print("    Backend:  python backend/app.py")
            print("    Frontend: cd frontend && npm run dev")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()
