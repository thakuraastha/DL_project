# 📁 Virasat Project Structure Documentation

This document provides a detailed explanation of the Virasat project structure and organization.

---

## 🗂️ Root Directory

```
virasat/
├── backend/              # Backend API server
├── frontend/             # Frontend React application
├── models/               # Trained ML models
├── checkpoints/          # Training checkpoints
├── logs/                 # Training and execution logs
├── data_collection/      # Dataset and scraping scripts
├── scripts/              # Utility scripts
├── config/               # Configuration files
├── tests/                # Test files
├── docs/                 # Documentation
├── notebooks/            # Jupyter notebooks (optional)
├── .env                  # Environment variables (not in git)
├── .env.example          # Environment template
├── .gitignore            # Git ignore rules
├── requirements.txt      # Python dependencies
└── README.md             # Main documentation
```

---

## 🔧 Backend Directory (`backend/`)

Contains the FastAPI backend server and related processing scripts.

```
backend/
├── app.py                    # Main FastAPI application
│   ├── API endpoints (6 total)
│   ├── Model loading
│   ├── Groq AI integration
│   └── CORS configuration
│
├── youtube_processor.py      # YouTube video processing
│   ├── Video download (yt-dlp)
│   ├── Frame extraction (OpenCV)
│   ├── Monument detection
│   └── Timeline generation
│
├── requirements.txt          # Backend Python dependencies
│   ├── fastapi
│   ├── tensorflow
│   ├── groq
│   ├── yt-dlp
│   └── opencv-python
│
└── __pycache__/             # Python cache (auto-generated)
```

### Key Files

#### `app.py`
- **Purpose**: Main API server
- **Port**: 8000
- **Endpoints**:
  - `POST /predict` - Image classification
  - `POST /process-youtube` - Video analysis
  - `POST /chat` - Chatbot streaming
  - `POST /identify-specific` - Specific monument ID
  - `GET /monuments` - List all classes
  - `GET /monument/{name}` - Monument details

#### `youtube_processor.py`
- **Purpose**: Process YouTube videos
- **Features**:
  - Download videos using yt-dlp
  - Extract frames at specified FPS
  - Detect monuments in each frame
  - Generate timeline with timestamps
  - Save results to JSON

---

## 🎨 Frontend Directory (`frontend/`)

Contains the React frontend application with Vite build tool.

```
frontend/
├── src/
│   ├── components/              # React components
│   │   ├── Header.jsx          # Sacred header with blessings
│   │   ├── Hero.jsx            # Hero section with stats
│   │   ├── ImageUpload.jsx     # Image upload with drag & drop
│   │   ├── YouTubeInput.jsx    # YouTube URL input
│   │   ├── Results.jsx         # Results display
│   │   ├── ChatBot.jsx         # Floating chatbot
│   │   └── Footer.jsx          # Footer with info
│   │
│   ├── App.jsx                 # Main app component
│   ├── main.jsx                # React entry point
│   └── index.css               # Tailwind CSS styles
│
├── public/                     # Static assets
│   └── vite.svg               # Vite logo
│
├── index.html                  # HTML template
├── package.json                # Node dependencies
├── package-lock.json           # Dependency lock file
├── vite.config.js              # Vite configuration
├── tailwind.config.js          # Tailwind configuration
├── postcss.config.js           # PostCSS configuration
└── node_modules/               # Node packages (auto-generated)
```

### Key Components

#### `Header.jsx`
- Sacred blessing banner
- विरासत title with Om symbol
- Tricolor borders
- Responsive design

#### `Hero.jsx`
- Stats cards (30+, 11K+, 90%+)
- Feature cards (4 features)
- Floating monument icons
- Sacred quotes

#### `ImageUpload.jsx`
- Drag & drop file upload
- Image preview
- Upload progress
- Error handling

#### `YouTubeInput.jsx`
- YouTube URL input
- Optional title field
- Video preview (iframe)
- Processing status

#### `Results.jsx`
- ML predictions display
- Specific identification card
- Historical information
- Similar monuments grid
- Video timeline (for YouTube)

#### `ChatBot.jsx`
- Floating chat button
- Chat window (370×520px)
- Streaming responses
- Suggested questions
- Context awareness

#### `Footer.jsx`
- Sacred blessings
- Feature list
- Technology stack
- Copyright info

---

## 🤖 Models Directory (`models/`)

Contains trained machine learning models and metadata.

```
models/
├── virasat_final.keras          # Final trained model (45 epochs)
│   ├── Size: ~12 MB
│   ├── Architecture: MobileNetV2
│   ├── Input: 128×128×3
│   ├── Output: 30 classes
│   └── Parameters: 3,055,966
│
└── model_metadata.json          # Model metadata
    ├── model_name: "Virasat_MobileNetV2"
    ├── num_classes: 30
    ├── class_names: [...]
    ├── img_size: 128
    └── trained_at: "2026-05-02T22:52:43"
```

---

## 💾 Checkpoints Directory (`checkpoints/`)

Contains model checkpoints saved during training.

```
checkpoints/
├── virasat_best_model.keras     # Best model (highest val_accuracy)
│   ├── Epoch: 24 (Phase 2)
│   ├── Val Accuracy: 31.1%
│   └── Val Top-5: 75.2%
│
├── phase1_best.keras            # Best Phase 1 model
│   ├── Epoch: 19
│   └── Val Accuracy: 21.6%
│
└── virasat_mobilenet_best.h5    # Legacy format (if exists)
```

---

## 📊 Logs Directory (`logs/`)

Contains training logs and execution results.

```
logs/
├── phase1_history.csv           # Phase 1 training logs (20 epochs)
│   ├── epoch, accuracy, loss
│   ├── val_accuracy, val_loss
│   └── top5_acc, val_top5_acc
│
├── phase2_history.csv           # Phase 2 training logs (25 epochs)
│   ├── Fine-tuning results
│   └── Learning rate changes
│
├── final_test_results.json      # Test set evaluation
│   ├── loss: 2.677
│   └── accuracy: 0.3107
│
└── video_analysis_*.json        # YouTube processing results
    ├── Detected monuments
    ├── Timestamps
    └── Confidence scores
```

---

## 📦 Data Collection Directory (`data_collection/`)

Contains dataset and data collection scripts.

```
data_collection/
├── dataset/
│   └── clean/                   # Cleaned dataset
│       ├── Andaman_and_Nicobar_Islands/ (76 images)
│       ├── Archaeological_Sites/ (490 images)
│       ├── Forts/ (images)
│       ├── Mughal_Architecture/ (images)
│       ├── Palaces/ (images)
│       ├── Temples/ (images)
│       └── ... (30 categories total, 11,369 images)
│
├── bing_scraper.py              # Bing image scraper
├── categories.py                # Monument categories list
├── analyse_clean.py             # Dataset analysis script
├── analyse_raw.py               # Raw data analysis
└── count_unique.py              # Count unique images
```

---

## 🔧 Scripts Directory (`scripts/`)

Organized utility scripts for different purposes.

```
scripts/
├── training/                    # Training scripts
│   ├── train_virasat.py        # Main training script
│   │   ├── Phase 1: Frozen backbone
│   │   ├── Phase 2: Fine-tuning
│   │   └── Model saving
│   │
│   └── run_training.bat        # Training launcher (Windows)
│
├── setup/                       # Setup scripts
│   ├── install.bat             # Backend setup
│   ├── install_frontend.bat    # Frontend setup
│   └── setup.py                # Python setup script
│
└── run/                         # Run scripts
    ├── run_backend.bat         # Start backend server
    ├── run_frontend.bat        # Start frontend server
    ├── run_full_stack.bat      # Start both servers
    └── check_training_status.bat # Check training progress
```

---

## ⚙️ Config Directory (`config/`)

Contains configuration files.

```
config/
├── config.py                    # Python configuration
│   ├── Dataset paths
│   ├── Model parameters
│   ├── Training hyperparameters
│   └── API settings
│
└── .env.example                 # Environment template
    ├── GROQ_API_KEY=your_key_here
    ├── MODEL_PATH=models/virasat_final.keras
    └── PORT=8000
```

---

## 🧪 Tests Directory (`tests/`)

Contains test files for the application.

```
tests/
├── integration/                 # Integration tests
│   └── test_full_system.py     # Full system test
│       ├── Test image upload
│       ├── Test YouTube processing
│       ├── Test chatbot
│       └── Test API endpoints
│
└── unit/                        # Unit tests (future)
    ├── test_model.py           # Model tests
    ├── test_api.py             # API tests
    └── test_components.py      # Component tests
```

---

## 📚 Docs Directory (`docs/`)

Contains project documentation.

```
docs/
├── COMPLETE_SETUP_GUIDE.md      # Setup instructions
├── COMPLETE_SYSTEM_OVERVIEW.md  # System overview
├── PROJECT_STATUS.md            # Current status
├── PROJECT_STRUCTURE.md         # This file
├── PHASE1_COMPLETE.md           # Phase 1 completion
├── PHASE2_COMPLETE.md           # Phase 2 completion
├── PHASE_6_COMPLETE.md          # Phase 6 completion
├── FRONTEND_ENHANCEMENTS.md     # Frontend changes
├── TRAINING_FIXED.md            # Training fixes
├── VISUAL_CHANGES_SUMMARY.md    # Visual updates
└── Presubmission.txt            # Pre-submission notes
```

---

## 📓 Notebooks Directory (`notebooks/`)

Contains Jupyter notebooks for analysis and experimentation.

```
notebooks/
├── data_exploration.ipynb       # Dataset exploration
├── model_analysis.ipynb         # Model performance analysis
├── error_analysis.ipynb         # Error analysis
└── visualization.ipynb          # Results visualization
```

---

## 🔐 Environment Files

### `.env` (Not in Git)
```env
# Groq AI API Key
GROQ_API_KEY=your_actual_api_key_here

# Model Configuration
MODEL_PATH=models/virasat_final.keras
IMG_SIZE=128

# Server Configuration
BACKEND_PORT=8000
FRONTEND_PORT=3000

# Training Configuration (optional)
BATCH_SIZE=32
EPOCHS=50
```

### `.env.example` (Template)
```env
# Groq AI API Key (Get from https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here

# Model Configuration
MODEL_PATH=models/virasat_final.keras
IMG_SIZE=128

# Server Configuration
BACKEND_PORT=8000
FRONTEND_PORT=3000
```

---

## 📝 Root Files

### `requirements.txt`
Python dependencies for the entire project:
```
fastapi==0.115.0
uvicorn==0.30.6
tensorflow==2.18.0
groq==0.11.0
python-multipart==0.0.9
pillow==10.4.0
opencv-python==4.10.0.84
yt-dlp==2024.8.6
python-dotenv==1.0.1
```

### `.gitignore`
```
# Python
__pycache__/
*.py[cod]
*.so
.Python
env/
venv/

# Environment
.env

# Models (large files)
*.h5
*.keras

# Node
node_modules/
dist/

# Logs
logs/*.csv
logs/*.json

# OS
.DS_Store
Thumbs.db
```

---

## 📏 File Size Guidelines

### Small Files (<1 MB)
- Python scripts
- Configuration files
- Documentation
- Frontend components

### Medium Files (1-50 MB)
- Trained models (~12 MB)
- Checkpoints (~12 MB)
- Training logs

### Large Files (>50 MB)
- Dataset (11,369 images, ~2 GB)
- Video files (temporary)

---

## 🔄 Data Flow

```
User Upload Image
    ↓
Frontend (ImageUpload.jsx)
    ↓
Backend API (/predict)
    ↓
ML Model (virasat_final.keras)
    ↓
Groq AI (specific identification)
    ↓
Backend Response
    ↓
Frontend (Results.jsx)
    ↓
Display to User
```

---

## 🎯 Best Practices

### File Organization
- ✅ Keep related files together
- ✅ Use descriptive names
- ✅ Separate concerns (backend/frontend)
- ✅ Document everything

### Code Organization
- ✅ One component per file
- ✅ Reusable functions
- ✅ Clear naming conventions
- ✅ Comments for complex logic

### Asset Management
- ✅ Optimize images
- ✅ Use CDN for large files
- ✅ Lazy load components
- ✅ Cache static assets

---

## 🙏 जय भवानी, जय एकलिंग जी, जय मेवाड़
## 🇮🇳 भारत माता की जय

**Project structure organized for maximum clarity and maintainability!**
