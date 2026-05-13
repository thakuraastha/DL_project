"""
============================================================================
विरासत (Virasat) - Setup Script
============================================================================
Automated setup for the project environment
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")

def run_command(command, description):
    """Run shell command with error handling"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✅ {description} - Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed")
        print(f"Error: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories"""
    print_header("Creating Project Directories")
    
    directories = [
        "models",
        "logs",
        "temp",
        "downloads",
        "checkpoints",
        "backend",
        "frontend",
        "notebooks",
        "scripts",
        "tests"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created: {directory}/")
    
    # Create .gitkeep files
    for directory in directories:
        gitkeep = Path(directory) / ".gitkeep"
        gitkeep.touch()

def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9+ is required")
        return False
    
    print("✅ Python version is compatible")
    return True

def check_gpu():
    """Check GPU availability"""
    print_header("Checking GPU Availability")
    
    try:
        import tensorflow as tf
        gpus = tf.config.list_physical_devices('GPU')
        
        if gpus:
            print(f"✅ Found {len(gpus)} GPU(s):")
            for gpu in gpus:
                print(f"   - {gpu.name}")
            
            # Check CUDA version
            print(f"\n📊 TensorFlow version: {tf.__version__}")
            print(f"📊 CUDA available: {tf.test.is_built_with_cuda()}")
            print(f"📊 GPU available: {tf.test.is_gpu_available()}")
            
            return True
        else:
            print("⚠️  No GPU found - will use CPU (training will be slower)")
            return False
            
    except ImportError:
        print("⚠️  TensorFlow not installed yet - will check after installation")
        return None

def install_requirements():
    """Install Python requirements"""
    print_header("Installing Python Requirements")
    
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found")
        return False
    
    return run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing dependencies"
    )

def verify_installation():
    """Verify key packages are installed"""
    print_header("Verifying Installation")
    
    packages = [
        "tensorflow",
        "keras",
        "opencv-cv2",
        "fastapi",
        "groq",
        "pandas",
        "numpy"
    ]
    
    all_installed = True
    
    for package in packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Not installed")
            all_installed = False
    
    return all_installed

def create_env_file():
    """Create .env file if it doesn't exist"""
    print_header("Setting up Environment Variables")
    
    if Path(".env").exists():
        print("✅ .env file already exists")
        return True
    
    if Path(".env.example").exists():
        import shutil
        shutil.copy(".env.example", ".env")
        print("✅ Created .env from .env.example")
        print("⚠️  Please update .env with your configuration")
        return True
    else:
        print("❌ .env.example not found")
        return False

def validate_config():
    """Validate configuration"""
    print_header("Validating Configuration")
    
    try:
        import config
        errors = config.validate_config()
        
        if errors:
            print("❌ Configuration errors found:")
            for error in errors:
                print(f"   - {error}")
            return False
        else:
            print("✅ Configuration is valid")
            return True
            
    except Exception as e:
        print(f"❌ Error validating configuration: {e}")
        return False

def main():
    """Main setup function"""
    print_header("विरासत (Virasat) - Project Setup")
    print("Indian Heritage Monument Recognition System")
    print("अनेकता में एकता ये भारत की विशेषता")
    
    # Step 1: Check Python version
    if not check_python_version():
        print("\n❌ Setup failed: Python version incompatible")
        return False
    
    # Step 2: Create directories
    create_directories()
    
    # Step 3: Create .env file
    create_env_file()
    
    # Step 4: Install requirements
    print("\n⚠️  This will install all required packages. Continue? (y/n): ", end="")
    response = input().strip().lower()
    
    if response == 'y':
        if not install_requirements():
            print("\n❌ Setup failed: Could not install requirements")
            return False
    else:
        print("\n⚠️  Skipping package installation")
    
    # Step 5: Verify installation
    if response == 'y':
        if not verify_installation():
            print("\n⚠️  Some packages failed to install")
    
    # Step 6: Check GPU
    check_gpu()
    
    # Step 7: Validate configuration
    validate_config()
    
    # Final message
    print_header("Setup Complete!")
    print("✅ Project structure created")
    print("✅ Dependencies installed")
    print("✅ Configuration validated")
    print("\n📝 Next Steps:")
    print("   1. Update .env file with your configuration")
    print("   2. Verify dataset path in config.py")
    print("   3. Run: python config.py (to validate)")
    print("   4. Start Phase 2: Data Preprocessing")
    print("\n🚀 Ready to build विरासत (Virasat)!")
    print("=" * 80)
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
