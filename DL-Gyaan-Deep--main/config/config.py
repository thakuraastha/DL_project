"""
============================================================================
विरासत (Virasat) - Configuration Module
============================================================================
Central configuration for the entire application
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# PROJECT PATHS
# ============================================================================

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Data paths
DATASET_PATH = BASE_DIR / os.getenv("DATASET_PATH", "data_collection/dataset/clean")
METADATA_PATH = BASE_DIR / os.getenv("METADATA_PATH", "data_collection/dataset/final_metadata.csv")

# Model paths
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)
MODEL_PATH = MODELS_DIR / os.getenv("MODEL_PATH", "virasat_efficientnet_b3.h5")

# Logs
LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)
LOG_FILE = LOGS_DIR / "virasat.log"

# Temp directories
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)

DOWNLOADS_DIR = BASE_DIR / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)

# Checkpoints
CHECKPOINTS_DIR = BASE_DIR / "checkpoints"
CHECKPOINTS_DIR.mkdir(exist_ok=True)

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

MODEL_CONFIG = {
    "name": "EfficientNetB3",
    "input_size": int(os.getenv("MODEL_INPUT_SIZE", 300)),
    "num_classes": int(os.getenv("NUM_CLASSES", 145)),
    "weights": "imagenet",
    "include_top": False,
    "pooling": "avg"
}

# ============================================================================
# TRAINING CONFIGURATION
# ============================================================================

TRAINING_CONFIG = {
    "epochs": int(os.getenv("EPOCHS", 50)),
    "batch_size": int(os.getenv("BATCH_SIZE", 32)),
    "learning_rate": float(os.getenv("LEARNING_RATE", 0.001)),  # Increased for better learning
    "early_stopping_patience": int(os.getenv("EARLY_STOPPING_PATIENCE", 15)),  # More patience
    "reduce_lr_patience": int(os.getenv("REDUCE_LR_PATIENCE", 7)),  # More patience
    "train_split": float(os.getenv("TRAIN_SPLIT", 0.70)),
    "val_split": float(os.getenv("VAL_SPLIT", 0.15)),
    "test_split": float(os.getenv("TEST_SPLIT", 0.15)),
}

# ============================================================================
# DATA AUGMENTATION
# ============================================================================

AUGMENTATION_CONFIG = {
    "rotation_range": 15,
    "width_shift_range": 0.1,
    "height_shift_range": 0.1,
    "shear_range": 0.1,
    "zoom_range": 0.2,
    "horizontal_flip": True,
    "vertical_flip": False,
    "brightness_range": [0.8, 1.2],
    "fill_mode": "nearest"
}

# ============================================================================
# API CONFIGURATION
# ============================================================================

# Groq API
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "mixtral-8x7b-32768"

# Backend
BACKEND_CONFIG = {
    "host": os.getenv("BACKEND_HOST", "0.0.0.0"),
    "port": int(os.getenv("BACKEND_PORT", 8000)),
    "cors_origins": os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    "reload": True,
    "workers": 1
}

# Frontend
FRONTEND_CONFIG = {
    "port": int(os.getenv("FRONTEND_PORT", 3000)),
    "api_base_url": os.getenv("API_BASE_URL", "http://localhost:8000")
}

# ============================================================================
# VIDEO PROCESSING
# ============================================================================

VIDEO_CONFIG = {
    "max_duration": int(os.getenv("MAX_VIDEO_DURATION", 600)),  # 10 minutes
    "frame_extraction_fps": int(os.getenv("FRAME_EXTRACTION_FPS", 1)),  # 1 frame per second
    "max_frames": int(os.getenv("MAX_FRAMES_PER_VIDEO", 100)),
    "supported_formats": [".mp4", ".avi", ".mov", ".mkv", ".webm"]
}

# ============================================================================
# GPU CONFIGURATION
# ============================================================================

GPU_CONFIG = {
    "use_gpu": os.getenv("USE_GPU", "true").lower() == "true",
    "memory_limit": int(os.getenv("GPU_MEMORY_LIMIT", 6144))  # MB
}

# ============================================================================
# CACHE CONFIGURATION
# ============================================================================

CACHE_CONFIG = {
    "enable": os.getenv("ENABLE_CACHE", "true").lower() == "true",
    "ttl": int(os.getenv("CACHE_TTL", 3600))  # seconds
}

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    "level": os.getenv("LOG_LEVEL", "INFO"),
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": str(LOG_FILE)
}

# ============================================================================
# MONUMENT CATEGORIES (145 classes)
# ============================================================================

MONUMENT_CATEGORIES = [
    "Agra_Fort", "Aihole", "Ajanta_Caves", "Akbar's_tomb", "Albert_Hall_Museum",
    "Amber_Fort", "Andaman_and_Nicobar_Islands", "Andhra_Pradesh", "Archaeological_Sites",
    "Arunanchal_Pradesh", "Assam", "Badami", "Badami_cave_temples", "Badrinath_Temple",
    "Bekal_Fort", "Belur_Math", "Bibi_Ka_Maqbara", "Bihar", "Bodh_Gaya",
    "Buddhist_and_Jain_Heritage", "Buddhist_temples_in_India", "Caves_in_India",
    "Cellular_Jail", "Champaner", "Chand_Baori", "Chandigarh",
    "Chhatrapati_Shivaji_Terminus", "Chhattisgarh", "Chowmahalla_Palace",
    "City_Palace_Jaipur", "City_Palace_Udaipur", "Colonial_Heritage",
    "Cooch_Behar_Palace", "Dadra_and_Nagar_Haveli_and_Daman_and_Diu",
    "Daulatabad_Fort", "Delhi", "Dholavira", "Dilwara_Temples",
    "Dravidian_architecture", "Elephanta_Caves", "Ellora_Caves", "Fatehpur_Sikri",
    "Forts", "Forts_in_India", "Gateway_of_India", "Ghats_and_Riverfront",
    "Ghats_in_India", "Goa", "Gujarat", "Gulbarga_Fort", "Gwalior_Fort",
    "Hampi", "Har_Ki_Pauri", "Haryana", "Hawa_Mahal", "Hemis_Monastery",
    "Himachal_Pradesh", "Hoysaleswara_Temple", "India_Gate", "Indian_Museum",
    "Jagannath_Temple_Puri", "Jagannath_Temple,_Puri", "Jaisalmer",
    "Jaisalmer_Fort", "Jama_Masjid_Delhi", "Jammu_and_Kashmir", "Jharkhand",
    "Jodhpur", "Kamakhya_Temple", "Kangra_Fort", "Karnataka",
    "Kashi_Vishwanath_Temple", "Kedarnath_Temple", "Kerela", "Khajuraho",
    "Konark_Sun_Temple", "Ladakh", "Lakshadweep", "Lingaraja_Temple", "Lothal",
    "Madhya_Pradesh", "Mahabalipuram", "Mahabodhi_Temple", "Maharashtra",
    "Manipur", "Mattancherry_Palace", "Meghalaya", "Mizoram",
    "Monuments_and_Memorials", "Mosques_in_India", "Mughal_Architecture",
    "Museums", "Museums_in_India", "Mysore_Palace", "Nagaland", "Nalanda",
    "Odisha", "Orchha", "Palaces", "Palitana", "Pattadakal", "Puducherry",
    "Punjab", "Purana_Qila", "Qutb_Minar", "Raigad_Fort", "Rajarani_Temple",
    "Rajasthan", "Ranakpur_Jain_temple", "Rani_ki_vav", "Rashtrapati_Bhavan",
    "Red_Fort", "Rock-cut_architecture_in_India", "Rumtek_Monastery",
    "Salar_Jung_Museum", "Sanchi", "Sanchi_Stupa", "Sarnath", "Shore_Temple",
    "Sikkim", "Sindhudurg_Fort", "Sinhagad", "Somnath_Temple", "Stepwells",
    "Stepwells_and_Water_Heritage", "Stupas_in_India", "Sun_Temple_Modhera",
    "Taj_Mahal", "Tamil_Nadu", "Tawang_Monastery", "Telangana", "Temples",
    "Temples_in_India", "Tripura", "Udaipur", "UNESCO", "UNESCO_World_Heritage",
    "Uttar_Pradesh", "Uttarakhand", "Varanasi", "Victoria_Memorial_Kolkata",
    "Victoria_Memorial,_Kolkata", "Vittala_Temple", "Water_tanks_in_India",
    "West_Bengal"
]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_category_index(category_name: str) -> int:
    """Get index of category name"""
    try:
        return MONUMENT_CATEGORIES.index(category_name)
    except ValueError:
        return -1

def get_category_name(index: int) -> str:
    """Get category name from index"""
    if 0 <= index < len(MONUMENT_CATEGORIES):
        return MONUMENT_CATEGORIES[index]
    return "Unknown"

def validate_config():
    """Validate configuration"""
    errors = []
    
    # Check dataset path
    if not DATASET_PATH.exists():
        errors.append(f"Dataset path does not exist: {DATASET_PATH}")
    
    # Check Groq API key
    if not GROQ_API_KEY:
        errors.append("GROQ_API_KEY is not set in environment variables")
    
    # Check splits sum to 1.0
    total_split = TRAINING_CONFIG["train_split"] + TRAINING_CONFIG["val_split"] + TRAINING_CONFIG["test_split"]
    if abs(total_split - 1.0) > 0.01:
        errors.append(f"Train/Val/Test splits must sum to 1.0, got {total_split}")
    
    return errors

# ============================================================================
# INITIALIZATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("विरासत (Virasat) - Configuration Validation")
    print("=" * 80)
    
    errors = validate_config()
    
    if errors:
        print("\n❌ Configuration Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\n✅ Configuration is valid!")
    
    print(f"\n📁 Dataset Path: {DATASET_PATH}")
    print(f"📁 Models Directory: {MODELS_DIR}")
    print(f"📁 Logs Directory: {LOGS_DIR}")
    print(f"🔢 Number of Classes: {MODEL_CONFIG['num_classes']}")
    print(f"🖼️  Input Size: {MODEL_CONFIG['input_size']}x{MODEL_CONFIG['input_size']}")
    print(f"🎯 Batch Size: {TRAINING_CONFIG['batch_size']}")
    print(f"📊 Epochs: {TRAINING_CONFIG['epochs']}")
    print(f"🔑 Groq API Key: {'✅ Set' if GROQ_API_KEY else '❌ Not Set'}")
    print(f"🎮 GPU Enabled: {GPU_CONFIG['use_gpu']}")
    print("=" * 80)
