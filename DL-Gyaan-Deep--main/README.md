# 🙏 विरासत (Virasat) - Indian Heritage Monument Recognition System

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.18-orange.svg)](https://www.tensorflow.org/)
[![React](https://img.shields.io/badge/React-18.2-61dafb.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)

> **जय भवानी, जय एकलिंग जी, जय मेवाड़ 🙏**  
> **भारत माता की जय 🇮🇳**

An AI-powered full-stack web application for recognizing and learning about Indian heritage monuments. Built with deep learning (MobileNetV2) and enhanced with Groq AI for specific monument identification and interactive Q&A.

---

## 📋 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [System Architecture](#-system-architecture)
- [Model Performance](#-model-performance)
- [API Documentation](#-api-documentation)
- [Technologies Used](#-technologies-used)

---

## ✨ Features

### 🖼️ Image Recognition
- Upload monument images for instant identification
- Top-5 predictions with confidence scores
- Specific monument identification using AI
- Historical information and interesting facts
- Similar monument recommendations

### 🎬 YouTube Video Analysis
- Process YouTube videos to detect monuments
- AI-generated video summaries
- Timeline with monument appearances and timestamps
- Specific monument identification for each detection
- Historical context for all detected monuments

### 💬 Interactive Chatbot
- Context-aware Q&A about Indian heritage
- Streaming responses for real-time interaction
- Conversation history (last 10 messages)
- Suggested questions for quick start
- Knows which monument you just detected

### 🎨 Indian Heritage Theme
- Sacred blessings: "जय भवानी, जय एकलिंग जी, जय मेवाड़"
- Tricolor design (Saffron-White-Green)
- Traditional patterns (Mandala, Paisley, Rangoli)
- Om symbol and lotus flower animations
- Sanskrit quotes and Hindi text

---

## 📁 Project Structure

```
virasat/
├── backend/                      # FastAPI backend server
│   ├── app.py                   # Main API application
│   ├── youtube_processor.py     # YouTube video processing
│   └── requirements.txt         # Python dependencies
│
├── frontend/                     # React frontend application
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── Header.jsx       # Sacred header with blessings
│   │   │   ├── Hero.jsx         # Hero section with stats
│   │   │   ├── ImageUpload.jsx  # Image upload component
│   │   │   ├── YouTubeInput.jsx # YouTube URL input
│   │   │   ├── Results.jsx      # Results display
│   │   │   ├── ChatBot.jsx      # Floating chatbot
│   │   │   └── Footer.jsx       # Footer with info
│   │   ├── App.jsx              # Main app component
│   │   ├── main.jsx             # React entry point
│   │   └── index.css            # Tailwind styles
│   ├── package.json             # Node dependencies
│   ├── vite.config.js           # Vite configuration
│   └── tailwind.config.js       # Tailwind configuration
│
├── models/                       # Trained models
│   ├── virasat_final.keras      # Final trained model
│   └── model_metadata.json      # Model metadata (30 classes)
│
├── checkpoints/                  # Training checkpoints
│   └── virasat_best_model.keras # Best model checkpoint
│
├── logs/                         # Training logs
│   ├── phase1_history.csv       # Phase 1 training logs
│   ├── phase2_history.csv       # Phase 2 training logs
│   └── final_test_results.json  # Test results
│
├── data_collection/              # Dataset and collection scripts
│   ├── dataset/
│   │   └── clean/               # Cleaned dataset (11,369 images)
│   ├── bing_scraper.py          # Image scraper
│   ├── categories.py            # Monument categories
│   └── analyse_clean.py         # Dataset analysis
│
├── scripts/                      # Utility scripts
│   ├── training/                # Training scripts
│   │   ├── train_virasat.py     # Main training script
│   │   └── run_training.bat     # Training launcher
│   ├── setup/                   # Setup scripts
│   │   ├── install.bat          # Backend setup
│   │   ├── install_frontend.bat # Frontend setup
│   │   └── setup.py             # Python setup
│   └── run/                     # Run scripts
│       ├── run_backend.bat      # Start backend
│       ├── run_frontend.bat     # Start frontend
│       └── run_full_stack.bat   # Start both servers
│
├── config/                       # Configuration files
│   ├── config.py                # Python config
│   └── .env.example             # Environment variables template
│
├── tests/                        # Test files
│   ├── integration/             # Integration tests
│   │   └── test_full_system.py
│   └── unit/                    # Unit tests
│
├── docs/                         # Documentation
│   ├── COMPLETE_SETUP_GUIDE.md
│   ├── COMPLETE_SYSTEM_OVERVIEW.md
│   └── PROJECT_STATUS.md
│
├── .env                         # Environment variables (not in git)
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+
- npm or yarn
- Groq API key ([Get one here](https://console.groq.com))

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/virasat.git
cd virasat
```

### 2. Setup Backend
```bash
# Install Python dependencies
pip install -r requirements.txt

# Create .env file
copy config\.env.example .env
# Edit .env and add your GROQ_API_KEY
```

### 3. Setup Frontend
```bash
# Install Node dependencies
cd frontend
npm install
cd ..
```

### 4. Run Application

**Run Both Servers (Recommended)**
```bash
scripts\run\run_full_stack.bat
```

**Or Run Separately**
```bash
# Terminal 1 - Backend
scripts\run\run_backend.bat

# Terminal 2 - Frontend
scripts\run\run_frontend.bat
```

### 5. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│                    (React + Tailwind CSS)                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND                         │
│                     (Python 3.12)                            │
├─────────────────────────────────────────────────────────────┤
│  • Image Upload Endpoint                                     │
│  • YouTube Processing Endpoint                               │
│  • Chatbot Streaming Endpoint                                │
│  • Specific Identification Endpoint                          │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
┌───────────────────────────┐   ┌───────────────────────────┐
│   ML MODEL (MobileNetV2)  │   │      GROQ AI API          │
│   • 30 Monument Classes   │   │  • Specific Identification│
│   • 75.62% Top-5 Accuracy │   │  • Historical Info        │
│   • 128×128 Input         │   │  • Video Summaries        │
│   • 3M Parameters         │   │  • Chatbot Responses      │
└───────────────────────────┘   └───────────────────────────┘
```

---

## 📊 Model Performance

### Training Details
- **Architecture**: MobileNetV2 (Transfer Learning from ImageNet)
- **Input Size**: 128×128 RGB images
- **Classes**: 30 monument categories (merged from 145 raw categories)
- **Training Images**: 11,369 images
- **Training Strategy**: 
  - Phase 1: Frozen backbone (20 epochs)
  - Phase 2: Fine-tune top-40 layers (25 epochs)
- **Total Training Time**: 3.12 hours (CPU-only)

### Performance Metrics
| Metric | Value |
|--------|-------|
| **Top-1 Accuracy** | 31.07% |
| **Top-5 Accuracy** | 75.62% |
| **Inference Time** | ~50ms per image |
| **Model Size** | 3,055,966 parameters |

### Monument Categories (30 Classes)
- Andaman and Nicobar Islands
- Archaeological Sites
- Buddhist and Jain Heritage
- Colonial Heritage
- **Forts**
- Ghats and Riverfront
- Monuments and Memorials
- **Mughal Architecture**
- Museums
- **Palaces**
- Stepwells and Water Heritage
- **Temples**
- **UNESCO World Heritage**
- And 17 more state-specific categories

---

## 🔌 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. Image Classification
```http
POST /predict
Content-Type: multipart/form-data

Parameters:
- file: Image file (JPG, PNG)
- include_info: boolean (optional, default: true)
- include_similar: boolean (optional, default: true)

Response:
{
  "monument_name": "Mughal_Architecture",
  "confidence": 0.452,
  "specific_monument": "Taj Mahal",
  "top_5_predictions": [...],
  "historical_info": {...},
  "similar_monuments": [...]
}
```

#### 2. YouTube Video Processing
```http
POST /process-youtube
Content-Type: application/x-www-form-urlencoded

Parameters:
- youtube_url: string (required)
- video_title: string (optional)
- fps: integer (default: 1)
- max_frames: integer (default: 60)

Response:
{
  "video_summary": "AI-generated summary...",
  "monument_summary": {...},
  "specific_identifications": {...}
}
```

#### 3. Interactive Chatbot
```http
POST /chat
Content-Type: application/json

Body:
{
  "message": "Tell me about Taj Mahal",
  "monument_context": "Taj_Mahal",
  "history": [...]
}

Response: Server-Sent Events (Streaming)
```

For complete API documentation, visit: http://localhost:8000/docs

---

## 🛠️ Technologies Used

### Backend
- **Python 3.12** - Programming language
- **FastAPI** - Web framework
- **TensorFlow 2.18** - Deep learning framework
- **Groq AI** - LLM API for AI features
- **yt-dlp** - YouTube video downloader
- **OpenCV** - Image processing

### Frontend
- **React 18** - UI library
- **Vite 5** - Build tool
- **Tailwind CSS 3** - Utility-first CSS framework
- **Framer Motion** - Animation library
- **Axios** - HTTP client
- **React Dropzone** - File upload

### Machine Learning
- **MobileNetV2** - Base architecture (transfer learning)
- **ImageNet** - Pre-trained weights
- **Data Augmentation** - Training enhancement

---

## 🙏 Acknowledgments

- **Indian Heritage** - For the rich cultural legacy
- **TensorFlow Team** - For the amazing deep learning framework
- **Groq** - For the powerful AI API
- **React Team** - For the excellent UI library

---

## 🕉️ Sacred Blessing

> **वसुधैव कुटुम्बकम्** - The World is One Family

**जय भवानी, जय एकलिंग जी, जय मेवाड़ 🙏**  
**भारत माता की जय 🇮🇳**

---

**Made with ❤️ for Indian Heritage**
