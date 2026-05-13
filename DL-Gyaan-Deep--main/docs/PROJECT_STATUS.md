# विरासत (Virasat) - Project Status

## Phase Completion Status

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Project Setup & Environment | ✅ COMPLETE |
| Phase 2 | Data Preprocessing & Analysis | ✅ COMPLETE |
| Phase 3 | Model Architecture & Training | 🔄 TRAINING IN PROGRESS |
| Phase 4 | Model Evaluation & Testing | ⏳ Ready (run after training) |
| Phase 5 | Backend API Development | ✅ COMPLETE |
| Phase 6 | Frontend Development | ✅ COMPLETE |
| Phase 7 | Integration & Testing | ⏳ Run after training |

---

## Training Details

- **Model**: MobileNetV2 (ImageNet pretrained)
- **Classes**: 30 merged categories (from 145 raw)
- **Images**: 11,369 total
- **Input size**: 128×128
- **Strategy**: Phase-1 frozen (20 ep) → Phase-2 fine-tune top-40 layers (25 ep)
- **Expected accuracy**: 65-75% val accuracy, 88-92% top-5

### Run Training
```bash
python train_virasat.py
```

### Run Evaluation (after training)
```bash
python scripts/evaluate_model.py
```

---

## How to Run the Full Application

### Step 1 — Start Backend
```bash
python backend/app.py
```
Backend runs at: http://localhost:8000
API docs at: http://localhost:8000/docs

### Step 2 — Start Frontend
```bash
cd frontend
npm install   # first time only
npm run dev
```
Frontend runs at: http://localhost:3000

---

## Project Structure

```
virasat/
├── train_virasat.py          ← MAIN TRAINING SCRIPT
├── config.py                 ← Configuration
├── requirements.txt          ← Python dependencies
│
├── backend/
│   ├── app.py                ← FastAPI backend (updated for 30 classes)
│   └── youtube_processor.py  ← YouTube video processing
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── Hero.jsx
│   │   │   ├── ImageUpload.jsx
│   │   │   ├── Results.jsx
│   │   │   ├── YouTubeInput.jsx
│   │   │   └── Footer.jsx
│   │   └── index.css
│   └── package.json
│
├── scripts/
│   └── evaluate_model.py     ← Evaluation script (Phase 4)
│
├── models/                   ← Saved models (after training)
│   ├── virasat_final.keras
│   ├── virasat_efficientnet_b3_final.h5
│   └── model_metadata.json
│
├── checkpoints/              ← Best model during training
│   ├── virasat_best_model.keras
│   └── virasat_best_model.h5
│
├── logs/                     ← Training logs & plots
│   ├── class_names.json
│   ├── phase1_history.csv
│   ├── phase2_history.csv
│   ├── training_history.png
│   └── final_test_results.json
│
└── data_collection/
    └── dataset/clean/        ← 11,369 images, 145 folders
```

---

## 30 Merged Classes

| Class | Images |
|-------|--------|
| Temples | ~1947 |
| Forts | ~1687 |
| Palaces | ~1085 |
| Mughal_Architecture | ~1026 |
| Buddhist_and_Jain_Heritage | ~999 |
| Colonial_Heritage | ~916 |
| UNESCO_World_Heritage | ~897 |
| Archaeological_Sites | ~573 |
| Stepwells_and_Water_Heritage | ~485 |
| Ghats_and_Riverfront | ~330 |
| Museums | ~322 |
| Punjab | ~123 |
| Delhi | ~109 |
| ... (30 total) | |
