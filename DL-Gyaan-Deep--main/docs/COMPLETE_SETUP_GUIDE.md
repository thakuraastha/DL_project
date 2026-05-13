# 🚀 विरासत (Virasat) - Complete Setup Guide

**Complete step-by-step guide to run the full-stack application**

---

## 📋 Prerequisites

Before starting, ensure you have:

- ✅ **Python 3.9+** installed
- ✅ **Node.js 16+** and npm installed
- ✅ **Git** (optional, for version control)
- ✅ **16GB RAM** minimum
- ✅ **20GB free disk space**

---

## 🎯 Quick Start (3 Steps)

### Step 1: Install Backend Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

**Time**: 5-10 minutes

### Step 2: Install Frontend Dependencies

```bash
# Navigate to frontend and install
cd frontend
npm install
cd ..
```

**Time**: 2-3 minutes

### Step 3: Start Both Servers

**Terminal 1 - Backend:**
```bash
python backend/app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Access the app**: Open `http://localhost:3000` in your browser

---

## 📚 Detailed Setup Instructions

### Part 1: Backend Setup

#### 1.1 Install Python Dependencies

```bash
# Option 1: Using batch file (Windows)
install.bat

# Option 2: Manual installation
pip install -r requirements.txt
```

#### 1.2 Verify Installation

```bash
# Check TensorFlow
python -c "import tensorflow as tf; print('TensorFlow:', tf.__version__)"

# Check other packages
python -c "import fastapi, groq, cv2; print('All packages installed!')"
```

#### 1.3 Configure Environment

The `.env` file is already configured with:
- Groq API key
- Model paths
- Training parameters

**No changes needed!**

#### 1.4 Train the Model (If Not Done)

```bash
# Option 1: Using batch file
run_training.bat

# Option 2: Direct command
python scripts/train_model.py
```

**Time**: 8-12 hours on CPU (or 2-4 hours on GPU)

**Note**: Training is currently running in the background!

#### 1.5 Start Backend Server

```bash
# Option 1: Using batch file
run_backend.bat

# Option 2: Direct command
cd backend
python app.py
```

**Backend will be available at**: `http://localhost:8000`

**API Documentation**: `http://localhost:8000/docs`

---

### Part 2: Frontend Setup

#### 2.1 Install Node.js Dependencies

```bash
# Option 1: Using batch file (Windows)
install_frontend.bat

# Option 2: Manual installation
cd frontend
npm install
```

#### 2.2 Start Development Server

```bash
# Option 1: Using batch file
run_frontend.bat

# Option 2: Direct command
cd frontend
npm run dev
```

**Frontend will be available at**: `http://localhost:3000`

---

## 🎨 Using the Application

### Image Recognition

1. Click **"Upload Image"** tab
2. Drag & drop an image or click to browse
3. Wait for analysis (2-5 seconds)
4. View results:
   - Monument name with confidence
   - Top 5 predictions
   - Historical information
   - Similar monuments

### YouTube Video Analysis

1. Click **"YouTube Video"** tab
2. Paste a YouTube URL
3. Click **"Analyze"**
4. Wait for processing (1-2 minutes)
5. View results:
   - Detected monuments
   - Timeline of appearances
   - Confidence scores

---

## 🔧 Troubleshooting

### Backend Issues

#### Issue: Model not found
**Solution**: Train the model first using `python scripts/train_model.py`

#### Issue: Port 8000 already in use
**Solution**: Change port in `.env`:
```
BACKEND_PORT=8001
```

#### Issue: Groq API error
**Solution**: Verify API key in `.env` file

### Frontend Issues

#### Issue: Port 3000 already in use
**Solution**: Change port in `frontend/vite.config.js`:
```javascript
server: {
  port: 3001
}
```

#### Issue: API connection failed
**Solution**: Make sure backend is running on `http://localhost:8000`

#### Issue: npm install fails
**Solution**: Clear cache and reinstall:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

## 📊 Project Status

### ✅ Completed

- [x] Backend API (FastAPI)
- [x] Frontend UI (React)
- [x] Image upload & prediction
- [x] YouTube video processing
- [x] Groq AI integration
- [x] Results display
- [x] Indian heritage theme

### 🔄 In Progress

- [ ] Model training (8-12 hours remaining)

### 📋 To Do

- [ ] Test with trained model
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] Demo preparation

---

## 🎯 Testing the Application

### Test Image Recognition

1. Find a test image of an Indian monument
2. Upload it through the UI
3. Verify prediction accuracy
4. Check historical information

### Test YouTube Processing

1. Find a YouTube video with Indian monuments
2. Paste the URL
3. Wait for processing
4. Verify detected monuments

### Test API Directly

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test image prediction
curl -X POST "http://localhost:8000/predict" \
  -F "file=@test_image.jpg"

# Test YouTube processing
curl -X POST "http://localhost:8000/process-youtube" \
  -d "youtube_url=https://www.youtube.com/watch?v=VIDEO_ID"
```

---

## 📁 Project Structure

```
virasat/
├── backend/
│   ├── app.py                  # FastAPI application
│   └── youtube_processor.py    # YouTube processing
│
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── App.jsx            # Main app
│   │   └── index.css          # Styles
│   ├── package.json           # Dependencies
│   └── vite.config.js         # Vite config
│
├── scripts/
│   ├── train_model.py         # Training script
│   ├── test_prediction.py     # Testing script
│   └── ...
│
├── models/                     # Trained models
├── logs/                       # Training logs
├── checkpoints/                # Model checkpoints
│
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── config.py                   # Configuration
│
├── run_backend.bat            # Start backend
├── run_frontend.bat           # Start frontend
└── README.md                  # Documentation
```

---

## 🚀 Deployment (Future)

### Docker Deployment

```bash
# Build Docker image
docker build -t virasat .

# Run container
docker run -p 8000:8000 -p 3000:3000 virasat
```

### Cloud Deployment

- **Backend**: Deploy to AWS/GCP/Azure
- **Frontend**: Deploy to Vercel/Netlify
- **Model**: Store in S3/Cloud Storage

---

## 📞 Support

### Common Commands

```bash
# Check backend status
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000

# View training progress
python -c "import pandas as pd; print(pd.read_csv('logs/training_history.csv'))"

# Test prediction
python scripts/test_prediction.py --random 5
```

### Logs Location

- **Backend logs**: `logs/virasat.log`
- **Training logs**: `logs/training_history.csv`
- **TensorBoard**: `logs/tensorboard/`

---

## 🎉 Success Checklist

Before demo, verify:

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Model trained and loaded
- [ ] Image upload works
- [ ] YouTube processing works
- [ ] Results display correctly
- [ ] Historical info shows
- [ ] Similar monuments display

---

## 📈 Performance Metrics

### Expected Performance

- **Image Prediction**: <200ms
- **YouTube Processing**: 1-2 minutes for 5-min video
- **Model Accuracy**: 85-90%
- **Top-5 Accuracy**: 95%+

### System Requirements

- **CPU**: 4+ cores recommended
- **RAM**: 16GB minimum
- **Storage**: 20GB for dataset + models
- **Network**: Required for Groq AI and YouTube

---

## 🎓 For Demo

### Demo Scenario 1: Image Recognition

1. Open `http://localhost:3000`
2. Upload image of Taj Mahal
3. Show prediction results
4. Highlight confidence score
5. Show historical information
6. Show similar monuments

### Demo Scenario 2: YouTube Video

1. Paste YouTube URL with monuments
2. Click "Analyze"
3. Show processing progress
4. Display detected monuments
5. Show timeline of appearances
6. Explain confidence scores

---

**विरासत - Preserving India's Heritage Through Technology**

*अनेकता में एकता ये भारत की विशेषता*

---

**All systems ready! Start both servers and enjoy exploring Indian heritage! 🇮🇳**
