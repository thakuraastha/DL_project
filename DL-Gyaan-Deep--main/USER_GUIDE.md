# 🙏 विरासत (Virasat) - Complete User Guide

**जय भवानी, जय एकलिंग जी, जय मेवाड़**

## 📖 Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Image Upload Feature](#image-upload-feature)
4. [YouTube Video Analysis](#youtube-video-analysis)
5. [Interactive Chatbot](#interactive-chatbot)
6. [Understanding Results](#understanding-results)
7. [Tips for Best Results](#tips-for-best-results)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Introduction

**Virasat** (विरासत - meaning "Heritage" in Hindi) is an AI-powered system that helps you:
- 🖼️ **Identify Indian monuments** from photos
- 🎬 **Analyze YouTube videos** to detect monuments with timestamps
- 💬 **Learn about heritage** through an interactive chatbot
- 📚 **Discover history** with detailed information and recommendations

### How It Works (Without User Hints)

The system uses a **two-stage AI approach**:

1. **Stage 1 - ML Model (Broad Category)**:
   - Deep learning model analyzes the image
   - Predicts top-5 broad categories (e.g., "Monuments_and_Memorials", "Forts", "Temples")
   - Provides confidence scores

2. **Stage 2 - Groq AI (Specific Monument)**:
   - Takes the broad category from Stage 1
   - Uses a knowledge base of famous monuments per category
   - Analyzes architectural features and patterns
   - Identifies the **specific monument** (e.g., "India Gate", "Taj Mahal")
   - Provides confidence level (HIGH/MEDIUM/LOW) and reasoning

**Example Flow:**
```
User uploads photo (no description)
    ↓
ML Model: "Monuments_and_Memorials" (45% confidence)
    ↓
Groq AI: "This is India Gate in New Delhi"
         Confidence: HIGH
         Reasoning: "Distinctive arch structure characteristic of India Gate"
    ↓
System fetches historical information
    ↓
User sees: "India Gate (New Delhi)" with full details
```

---

## 🚀 Getting Started

### Step 1: Access the Application
Open your web browser and go to: **http://localhost:3000**

### Step 2: Explore the Interface
You'll see:
- **Header**: Sacred blessing and title
- **Hero Section**: Statistics and features
- **Two Tabs**: Image Upload and YouTube Video
- **Chatbot Button**: Bottom-right corner (floating)

---

## 🖼️ Image Upload Feature

### Basic Usage (No Context Needed)

1. **Click on "📸 Upload Image" tab**
2. **Upload your image** (drag & drop or click to browse)
3. **Wait for analysis** (5-10 seconds)
4. **View results** with specific monument identification

### With Optional Context (For Better Accuracy)

1. **Enter context** in the text field (optional):
   - Examples: "War memorial in Delhi", "White marble tomb in Agra", "Fort in Rajasthan"
2. **Upload image**
3. **Get more accurate results**

### What You'll See:

#### 1. **Specific Monument Identification** 🔍
```
🏆 India Gate (New Delhi)
Category: Monuments_and_Memorials
45.2% Confidence

🔍 AI Specific Identification
✅ HIGH Confidence
📍 New Delhi, Delhi
Why: Image shows distinctive arch structure characteristic of India Gate
Alternatives: Qutub Minar, Gateway of India
```

#### 2. **Top-5 Predictions**
```
1. Monuments_and_Memorials    45.2%  ████████████████████
2. Delhi                      23.1%  ██████████
3. Colonial_Heritage          15.8%  ███████
4. UNESCO_World_Heritage       8.4%  ████
5. Archaeological_Sites        7.5%  ███
```

#### 3. **Historical Information** 📜
```
📍 Location: New Delhi, Delhi
📅 Built: 1921-1931
👑 Built By: Sir Edwin Lutyens
🏛️ Architecture: Indo-Saracenic Revival
🏆 UNESCO Status: No
🌤️ Best Time to Visit: October to March

📖 Brief History:
India Gate is a war memorial located in New Delhi, built to commemorate 
the 70,000 Indian soldiers who died in World War I...

✨ Interesting Facts:
• Originally called All India War Memorial
• 42 meters tall
• Names of 13,300 servicemen inscribed on the walls
```

#### 4. **Similar Monuments** 🗺️
```
🏛️ Gateway of India (Mumbai)
🏛️ Red Fort (Delhi)
🏛️ Qutub Minar (Delhi)
🏛️ Rashtrapati Bhavan (Delhi)
🏛️ Victoria Memorial (Kolkata)
```

---

## 🎬 YouTube Video Analysis

### How to Use:

1. **Click on "🎬 YouTube Video" tab**
2. **Paste YouTube URL** (e.g., https://www.youtube.com/watch?v=...)
3. **Add optional title** (e.g., "Exploring Rajasthan Forts")
4. **Click "Analyze Video"**
5. **Wait for processing** (30-60 seconds)

### What You'll See:

#### 1. **AI Video Summary** 🎬
```
This video showcases the magnificent Chittorgarh Fort in Rajasthan, 
one of India's largest hill forts. Viewers will learn about its rich 
history spanning over 1,500 years, including tales of Rajput valor...
```

#### 2. **Monuments Detected with Timeline** ⏱️
```
🏰 Forts
🔍 Likely: Chittorgarh Fort (✅ HIGH confidence)
Appearances: 23 times
Avg confidence: 67.8%
Timestamps: 0:15, 0:45, 1:20, 2:10, 3:05, 4:30...

🏰 Palaces
🔍 Likely: Rana Kumbha Palace (⚠️ MEDIUM confidence)
Appearances: 8 times
Avg confidence: 54.2%
Timestamps: 2:30, 3:15, 4:00, 5:20...
```

#### 3. **Historical Information**
For each detected monument, you'll see full historical details.

---

## 💬 Interactive Chatbot

### How to Use:

1. **Click the chatbot button** (bottom-right corner)
2. **Type your question** about Indian monuments
3. **Press Enter or click Send**
4. **Watch the response stream** in real-time

### Example Questions:

**General Questions:**
- "Tell me about the Taj Mahal"
- "What are the UNESCO World Heritage Sites in India?"
- "Which are the most famous forts in Rajasthan?"
- "What is Mughal architecture?"

**Context-Aware Questions** (after uploading an image):
- "When was it built?"
- "Who built this monument?"
- "What is the best time to visit?"
- "Tell me more about its history"

### Features:
- ✅ **Streaming responses**: See text appear word-by-word
- ✅ **Context-aware**: Remembers the monument you just uploaded
- ✅ **Conversation history**: Maintains last 10 messages
- ✅ **Expert knowledge**: Powered by Groq AI (Llama 3.3 70B)

---

## 📊 Understanding Results

### Confidence Levels:

#### ✅ HIGH Confidence
- The AI is very certain about the identification
- Visual features strongly match the monument
- Context clues support the identification
- **Action**: Trust this result

#### ⚠️ MEDIUM Confidence
- The AI has a good guess but some uncertainty
- Multiple monuments share similar features
- Limited context available
- **Action**: Check alternatives, add more context

#### ❓ LOW Confidence
- The AI is uncertain about the identification
- Image quality may be poor
- Monument may be less common
- **Action**: Try uploading a clearer image or add context

### Understanding Categories:

The ML model predicts **30 broad categories**:
- **Geographic**: Delhi, Rajasthan, Tamil_Nadu, etc.
- **Architectural**: Forts, Temples, Palaces, Mosques
- **Heritage Type**: UNESCO_World_Heritage, Archaeological_Sites
- **Style**: Mughal_Architecture, Dravidian_architecture
- **Feature**: Ghats_and_Riverfront, Stepwells

Groq AI then narrows these to **specific monuments**.

---

## 💡 Tips for Best Results

### For Image Upload:

#### ✅ DO:
- Use **clear, well-lit photos**
- Capture the **entire monument** or distinctive features
- Take photos from **iconic angles**
- Use **high-resolution images**
- Add **context description** if you know the location

#### ❌ DON'T:
- Upload blurry or dark images
- Use heavily filtered or edited photos
- Crop out important architectural features
- Upload images with too many people blocking the view

### For YouTube Videos:

#### ✅ DO:
- Use videos with **clear monument footage**
- Add **descriptive titles** (e.g., "Chittorgarh Fort Tour")
- Use videos with **good lighting**
- Choose videos that **focus on monuments** (not vlogs)

#### ❌ DON'T:
- Use very long videos (system analyzes first 60 frames)
- Use videos with poor quality or shaky footage
- Use videos where monuments appear briefly

### For Chatbot:

#### ✅ DO:
- Ask **specific questions**
- Upload an image first for **context-aware answers**
- Ask **follow-up questions** to learn more
- Use the chatbot to **explore similar monuments**

#### ❌ DON'T:
- Ask questions unrelated to Indian heritage
- Expect the chatbot to identify images (use upload feature)

---

## 🔧 Troubleshooting

### Problem: "Failed to process image"

**Solutions:**
1. Check if backend is running (http://localhost:8000)
2. Verify image format (JPG, JPEG, PNG, WEBP)
3. Try a smaller image file (< 10MB)
4. Refresh the page and try again

### Problem: "Low confidence" results

**Solutions:**
1. Add context description (location, type, etc.)
2. Upload a clearer, better-lit image
3. Try a different angle of the same monument
4. Check if the monument is in the system's knowledge base

### Problem: Chatbot not responding

**Solutions:**
1. Check internet connection
2. Verify Groq API key is configured
3. Try refreshing the page
4. Check browser console for errors

### Problem: YouTube video not processing

**Solutions:**
1. Verify the YouTube URL is correct
2. Check if the video is public (not private)
3. Ensure yt-dlp is installed: `pip install yt-dlp`
4. Try a different video

### Problem: Frontend not loading

**Solutions:**
1. Check if frontend is running: `cd frontend && npm run dev`
2. Clear browser cache
3. Try a different browser
4. Check console for errors (F12)

---

## 🎯 Example Use Cases

### Use Case 1: Tourist Planning
**Scenario**: You're planning a trip to Delhi and want to learn about monuments.

**Steps**:
1. Upload India Gate photo → Get historical info
2. Click similar monuments → Discover Red Fort, Qutub Minar
3. Ask chatbot: "What's the best time to visit Red Fort?"
4. Get personalized recommendations

### Use Case 2: Student Research
**Scenario**: You're writing a report on Mughal architecture.

**Steps**:
1. Upload Taj Mahal photo → Get architectural details
2. Check similar monuments → Find other Mughal structures
3. Ask chatbot: "What are the characteristics of Mughal architecture?"
4. Gather comprehensive information

### Use Case 3: Video Content Analysis
**Scenario**: You watched a heritage video and want to know the monuments.

**Steps**:
1. Paste YouTube URL
2. Get AI summary and timeline
3. See which monuments appear at which timestamps
4. Learn about each monument's history

### Use Case 4: Heritage Exploration
**Scenario**: You have a photo but don't know what monument it is.

**Steps**:
1. Upload photo (no context needed)
2. System identifies: "Charminar (Hyderabad)"
3. Read historical information
4. Explore similar monuments in the region

---

## 📈 System Accuracy

### What to Expect:

**Famous Monuments** (Taj Mahal, India Gate, Red Fort):
- ✅ HIGH confidence identification
- ✅ Accurate historical information
- ✅ Relevant recommendations

**Regional Monuments** (State-specific temples, forts):
- ⚠️ MEDIUM confidence identification
- ✅ Good historical information
- ✅ Category-based recommendations

**Less Common Monuments**:
- ❓ LOW confidence identification
- ⚠️ May need user context
- ✅ General category information

### Accuracy Metrics:
- **ML Model Top-1**: ~31% (broad category)
- **ML Model Top-5**: ~76% (broad category)
- **Groq AI Specific ID**: Context-dependent (HIGH for famous monuments)

---

## 🌟 Advanced Features

### 1. Context-Aware Identification
The system uses multiple signals:
- ML model predictions (top-5 categories)
- User-provided description
- Filename hints
- Category knowledge base (famous monuments per category)

### 2. Knowledge Base
Pre-defined lists of famous monuments per category:
- **Monuments_and_Memorials**: India Gate, Gateway of India, Charminar...
- **Forts**: Chittorgarh Fort, Mehrangarh Fort, Amber Fort...
- **Temples**: Konark Sun Temple, Meenakshi Temple, Khajuraho...
- **Mughal_Architecture**: Taj Mahal, Red Fort, Agra Fort...

### 3. Streaming Chatbot
Real-time word-by-word responses for better UX.

### 4. Video Timeline
Precise timestamps for monument appearances in videos.

---

## 🙏 Final Notes

**Virasat** is designed to help you explore and learn about India's rich cultural heritage. The system combines:
- 🤖 **Deep Learning**: For broad category prediction
- 🧠 **AI Intelligence**: For specific monument identification
- 📚 **Knowledge Base**: For accurate historical information
- 💬 **Interactive Chat**: For personalized learning

**Remember**: The system works best with clear images and can identify monuments even without user hints by using its two-stage AI approach.

---

**जय भवानी, जय एकलिंग जी, जय मेवाड़ 🙏**

**भारत माता की जय 🇮🇳**

**🕉️ वसुधैव कुटुम्बकम् - The World is One Family 🕉️**

---

## 📞 Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review the [SYSTEM_STATUS_AND_TESTING.md](SYSTEM_STATUS_AND_TESTING.md) file
3. Check backend logs for errors
4. Verify all dependencies are installed

**Happy Heritage Exploration! 🏛️**
