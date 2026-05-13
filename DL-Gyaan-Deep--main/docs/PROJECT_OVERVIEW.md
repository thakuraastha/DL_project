# BharatDrishti: AI-Based Indian Heritage Recognition System

## Project Overview

BharatDrishti is a deep learning-based system that automatically recognizes Indian heritage monuments from images and generates meaningful historical descriptions. The system combines computer vision (CNNs) and natural language processing (Transformers) to create an intelligent, educational tool for students, researchers, and tourists.

---

## Problem Statement

India has thousands of heritage sites and monuments, but structured information about them is not easily accessible. There is no intelligent system that can:
- Automatically identify cultural monuments from images
- Explain their historical significance
- Provide contextual information in multiple languages
- Detect damage or vandalism on heritage sites

This project aims to solve these problems using modern deep learning techniques.

---

## Project Objectives

1. Build an image classification model for Indian heritage monument recognition
2. Generate contextual historical descriptions using NLP models
3. Integrate vision and language into a unified multimodal AI system
4. Develop a user-friendly web interface for interaction
5. Enable damage detection for heritage conservation (Phase 2)
6. Promote awareness of Indian culture and history

---

## Key Features

### Phase 1: Core System
- **Monument Recognition**: Classify images into 100+ monument categories
- **Historical Context Generation**: Generate descriptions with historical facts, architectural style, dynasty, and period
- **Multilingual Support**: Output in English, Hindi, and regional languages
- **Web Interface**: Simple Streamlit-based interface for image upload and results

### Phase 2: Advanced Features (Future Enhancement)
- **Vandalism/Damage Detection**: Compare monument images to detect graffiti, structural damage, or deterioration
- **Lost Heritage Recovery**: Identify unclassified or lesser-known heritage sites
- **Mobile App Integration**: Real-time recognition using smartphone camera
- **AR/VR Integration**: Virtual heritage tours

---

## Technical Architecture

```
Input: Image of Heritage Monument
         ↓
CNN Model (ResNet50/EfficientNet/ViT)
    - Feature Extraction
    - Classification into 100+ categories
         ↓
Transformer Model (T5/BERT/BLIP)
    - Historical context generation
    - Multilingual description
         ↓
Output: Monument Name + Historical Description + Facts
```

---

## Dataset Strategy

### Target: 20,000 Images across 100 Categories

### Data Sources (All Free & Legal)
1. **Wikimedia Commons** - Largest source, Creative Commons licensed
2. **Wikipedia** - Images paired with text descriptions
3. **ASI Website** (asi.nic.in) - Official monument galleries
4. **Sahapedia** - Cultural knowledge base
5. **Google Images** - Supplementary scraping with proper filtering

### Dataset Structure
- **100 Monument Categories** including:
  - UNESCO World Heritage Sites (Taj Mahal, Hampi, Ajanta Caves, etc.)
  - Major Forts (Red Fort, Amber Fort, Golconda Fort, etc.)
  - Temple Architectural Styles (Dravidian, Nagara, Vesara)
  - Palaces (Mysore Palace, Hawa Mahal, etc.)
  - Buddhist/Jain Sites (Sanchi Stupa, Nalanda, etc.)
  - Regional Heritage (state-wise distribution)

### Data Quality Standards
- Minimum resolution: 224x224 pixels
- Clear, unobstructed monument views
- Diverse angles and lighting conditions
- Metadata: Category, source, description, historical period, location

---

## Methodology

### Step 1: Data Collection (Week 1)
- Automated scraping from multiple sources
- Image downloading with metadata
- Quality filtering and deduplication

### Step 2: Data Preprocessing (Week 1)
- Image resizing and normalization
- Data augmentation (rotation, flip, brightness)
- Train/validation/test split (70/15/15)
- Text cleaning and tokenization

### Step 3: Model Development (Week 2-3)

**Image Classification:**
- Baseline: ResNet50 (transfer learning)
- Improved: EfficientNetB4
- Advanced: Vision Transformer (ViT)
- Compare accuracy across architectures

**Text Generation:**
- Fine-tune T5 model on ASI descriptions
- Train on monument-specific historical text
- Generate structured output: Name, Period, Dynasty, Architecture, Facts

### Step 4: Integration (Week 3)
- Combine vision and language models
- Build inference pipeline
- Optimize for speed and accuracy

### Step 5: Deployment (Week 4)
- Streamlit web interface
- Input: Upload image
- Output: Monument name + historical context
- Add multilingual toggle

---

## Technology Stack

### Programming & Libraries
- **Language**: Python 3.9+
- **Deep Learning**: PyTorch / TensorFlow
- **Computer Vision**: torchvision, OpenCV, Pillow
- **NLP**: Transformers (Hugging Face), NLTK
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn
- **Web Framework**: Streamlit
- **Version Control**: Git & GitHub

### Models
- **CNN**: ResNet50, EfficientNet, Vision Transformer (ViT)
- **Transformer**: T5, BERT, BLIP (for multimodal learning)
- **Optional**: CLIP (fine-tuned on Indian heritage)

### Infrastructure
- **Training**: Local machine / Google Colab (free GPU)
- **Storage**: Local disk (10-15GB required)
- **Deployment**: Streamlit Cloud (free tier)

---

## Project Timeline

| Week | Task | Deliverable |
|------|------|-------------|
| 1 | Data collection & preprocessing | 20K images dataset ready |
| 2 | CNN model training & evaluation | Classification model with 85%+ accuracy |
| 3 | NLP model fine-tuning & integration | Text generation working |
| 4 | Web interface & deployment | Live demo on Streamlit |
| 5+ | Phase 2: Damage detection (optional) | Enhanced model |

---

## Expected Outcomes

1. **Accurate Classification**: 85%+ accuracy on 100 monument categories
2. **Meaningful Descriptions**: Contextual historical information generation
3. **Accessible Knowledge**: User-friendly interface for anyone to use
4. **Educational Tool**: Resource for students, researchers, and tourists
5. **Publishable Dataset**: New "Indian Heritage Dataset (IHD-20K)" released publicly
6. **Real-World Impact**: Tool for heritage conservation and tourism

---

## Real-World Applications

1. **Digital Museums**: Virtual tours with AI-powered guides
2. **Education**: Interactive learning tool for history students
3. **Tourism**: Smart travel companion for heritage site visitors
4. **Conservation**: ASI can use damage detection for monitoring
5. **Accessibility**: Audio descriptions for visually impaired visitors
6. **Research**: Archaeologists can identify unclassified artifacts

---

## Novel Contributions

1. **First comprehensive Indian heritage image dataset** (100 categories, 20K images)
2. **Domain-specific fine-tuning** of vision and language models on Indian cultural data
3. **Multimodal system** combining recognition + explanation
4. **Multilingual output** making heritage accessible to all Indians
5. **Damage detection capability** for conservation efforts

---

## Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| Limited labeled datasets | Build custom dataset from open sources |
| High computational cost | Use transfer learning, free Colab GPU |
| Cultural complexity | Structured ontology: Monument → Dynasty → Period |
| Accurate historical info | Fine-tune on ASI official descriptions |
| Multilingual support | Use mT5 (multilingual T5) model |

---

## Future Enhancements

1. **Mobile Application**: Android/iOS app with camera integration
2. **AR/VR Tours**: Immersive heritage exploration
3. **Expanded Coverage**: Include festivals, art forms, traditional crafts
4. **Collaborative Platform**: Crowdsource images and descriptions
5. **Government Integration**: Partner with ASI for official deployment
6. **Regional Language Expansion**: Support for 10+ Indian languages

---

## Team Roles & Responsibilities

### Data Collection Team
- Scraping scripts development
- Image downloading and organization
- Quality control and filtering
- Metadata creation

### Model Development Team
- CNN architecture selection and training
- Hyperparameter tuning
- Model evaluation and comparison
- NLP model fine-tuning

### Integration & Deployment Team
- Pipeline integration
- Web interface development
- Testing and debugging
- Documentation

---

## Success Metrics

1. **Model Performance**:
   - Classification accuracy: >85%
   - Top-5 accuracy: >95%
   - Inference time: <2 seconds per image

2. **Dataset Quality**:
   - 20,000+ images collected
   - 100+ categories covered
   - <5% duplicate/low-quality images

3. **User Experience**:
   - Simple, intuitive interface
   - Fast response time
   - Accurate and informative descriptions

4. **Impact**:
   - Dataset released publicly on GitHub
   - Project demo shared with ASI/heritage organizations
   - Positive feedback from mentor and evaluators

---

## References & Resources

### Data Sources
- Open Government Data Platform India: https://data.gov.in
- Archaeological Survey of India: https://asi.nic.in
- Sahapedia: https://www.sahapedia.org
- Wikimedia Commons: https://commons.wikimedia.org
- Wikipedia: https://en.wikipedia.org

### Research Papers
- "Deep Residual Learning for Image Recognition" (ResNet)
- "An Image is Worth 16x16 Words: Transformers for Image Recognition" (ViT)
- "Exploring the Limits of Transfer Learning with T5"
- "BLIP: Bootstrapping Language-Image Pre-training"

### Technical Documentation
- PyTorch: https://pytorch.org/docs
- Hugging Face Transformers: https://huggingface.co/docs
- Streamlit: https://docs.streamlit.io

---

## Getting Started

### Prerequisites
- Python 3.9 or higher
- 10-15GB free disk space
- Stable internet connection
- Basic knowledge of Python, deep learning, and Git

### Installation
```bash
# Clone the repository
git clone https://github.com/[your-username]/bharatdrishti.git
cd bharatdrishti

# Install dependencies
pip install -r requirements.txt
```

### Project Structure
```
bharatdrishti/
├── data/
│   ├── raw/              # Downloaded images
│   ├── processed/        # Preprocessed images
│   └── metadata.csv      # Dataset information
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_model_training.ipynb
│   └── 04_evaluation.ipynb
├── src/
│   ├── scraper/          # Data collection scripts
│   ├── models/           # Model architectures
│   ├── utils/            # Helper functions
│   └── app.py            # Streamlit interface
├── models/               # Saved model weights
├── requirements.txt
└── README.md
```

---

## Contact & Collaboration

This project is open for collaboration. If you're interested in contributing or have suggestions, please reach out.

**Project Repository**: [GitHub link to be added]

**License**: MIT License (for code) + CC BY 4.0 (for dataset)

---

## Acknowledgments

- Archaeological Survey of India for heritage documentation
- Wikimedia Commons contributors
- Open source deep learning community
- Our mentor and institution for support

---

**Last Updated**: March 31, 2026

**Project Status**: Data Collection Phase

**Next Milestone**: Complete 20K image dataset by [target date]
