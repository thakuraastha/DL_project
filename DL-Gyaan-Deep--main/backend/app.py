"""
================================================================================
  विरासत (Virasat) - Backend API  v3.0
  Indian Heritage Monument Recognition System
================================================================================
"""

import os, sys, json, io, re, asyncio
from pathlib import Path
from typing import Optional, List, AsyncGenerator
from datetime import datetime

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ["TF_CPP_MIN_LOG_LEVEL"]  = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import tensorflow as tf
from tensorflow import keras
from dotenv import load_dotenv

from monument_database import MONUMENT_DATABASE, STATE_MONUMENTS

load_dotenv()

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="Virasat API", description="Indian Heritage Monument Recognition System", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Globals ───────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent.parent
MODELS_DIR  = BASE_DIR / "models"
CKPT_DIR    = BASE_DIR / "checkpoints"
LOGS_DIR    = BASE_DIR / "logs"

model       = None
CLASS_NAMES = []
IMG_SIZE    = 128

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL   = "llama-3.3-70b-versatile"


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    num_classes: int
    timestamp: str

class PredictionResponse(BaseModel):
    monument_name: str
    specific_monument: Optional[str] = None
    confidence: float
    top_5_predictions: List[dict]
    historical_info: Optional[str] = None
    similar_monuments: Optional[List[str]] = None
    nearby_monuments: Optional[List[dict]] = None

    class Config:
        extra = "allow"   # pass through any extra fields to frontend

class ChatRequest(BaseModel):
    message: str
    monument_context: Optional[str] = None
    history: Optional[List[dict]] = []

class IdentifyRequest(BaseModel):
    broad_category: str
    context_hint: Optional[str] = None
    top5_categories: Optional[List[str]] = []


# ── Startup ───────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    global model, CLASS_NAMES, IMG_SIZE

    print("=" * 70)
    print("  Virasat API v3.0 starting...")
    print("=" * 70)

    meta_path = MODELS_DIR / "model_metadata.json"
    cls_path  = LOGS_DIR   / "class_names.json"

    if meta_path.exists():
        with open(meta_path) as f:
            meta = json.load(f)
        CLASS_NAMES = meta.get("class_names", [])
        IMG_SIZE    = meta.get("img_size", 128)
        print(f"  Classes : {len(CLASS_NAMES)} (from model_metadata.json)")
    elif cls_path.exists():
        with open(cls_path) as f:
            CLASS_NAMES = json.load(f)
        print(f"  Classes : {len(CLASS_NAMES)} (from class_names.json)")

    candidates = [
        MODELS_DIR / "virasat_final.keras",
        MODELS_DIR / "virasat_efficientnet_b3_final.h5",
        CKPT_DIR   / "virasat_best_model.keras",
        CKPT_DIR   / "virasat_best_model.h5",
    ]
    for path in candidates:
        if path.exists():
            print(f"  Loading : {path.name}")
            try:
                model = keras.models.load_model(str(path))
                print(f"  Model   : OK  ({model.count_params():,} params)")
                break
            except Exception as e:
                print(f"  Failed  : {e}")

    if model is None:
        print("  WARNING : No trained model found.")

    groq_status = "configured" if GROQ_API_KEY else "NOT SET (set GROQ_API_KEY in .env)"
    print(f"  Groq    : {groq_status}")
    print("=" * 70)


# ── Groq client helper ────────────────────────────────────────────────────────

def get_groq_client():
    if not GROQ_API_KEY:
        raise HTTPException(503, "GROQ_API_KEY not set in .env file")
    from groq import Groq
    return Groq(api_key=GROQ_API_KEY)


# ── Image helpers ─────────────────────────────────────────────────────────────

def preprocess_image(image: Image.Image) -> np.ndarray:
    if image.mode != "RGB":
        image = image.convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE))
    arr   = np.array(image, dtype="float32") / 255.0
    return np.expand_dims(arr, axis=0)


def get_class_name(idx: int) -> str:
    if CLASS_NAMES and 0 <= idx < len(CLASS_NAMES):
        return CLASS_NAMES[idx]
    return f"Class_{idx}"


# ── Core Groq functions ───────────────────────────────────────────────────────

def get_monument_info(monument_name: str) -> dict:
    """Fetch comprehensive historical info for a monument."""
    try:
        client = get_groq_client()
        clean_name = monument_name.replace('_', ' ')
        prompt = f"""You are an expert Indian heritage historian. Provide accurate information about "{clean_name}".

Return ONLY valid JSON (no extra text, no truncation):
{{
  "name": "Full official name of {clean_name}",
  "location": "City, State",
  "built_year": "Year or period",
  "built_by": "Builder name and dynasty",
  "architecture_style": "Specific architectural style",
  "material": "Primary construction material",
  "dimensions": "Key dimensions or area",
  "unesco_status": "UNESCO World Heritage Site or Not a UNESCO site",
  "brief_history": "2-3 sentences of accurate history",
  "interesting_facts": ["Fact 1 with numbers", "Fact 2 architectural", "Fact 3 cultural", "Fact 4 unique"],
  "best_time_to_visit": "Best months to visit",
  "entry_fee": "Entry fee for Indians and foreigners",
  "visiting_hours": "Opening and closing times",
  "annual_visitors": "Annual visitor count",
  "nearby_city": "Nearest major city and distance"
}}"""
        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "Expert Indian heritage historian. Give accurate facts with real numbers. Return ONLY valid complete JSON."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.2,
            max_tokens=900,   # increased back — 700 was too low for all fields
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        return {"name": clean_name, "description": content}
    except Exception as e:
        return {
            "name": monument_name.replace("_", " "),
            "description": "Historical information temporarily unavailable.",
        }


def identify_specific_monument(
    broad_category: str,
    context_hint: str = "",
    top5_categories: List[str] = None,
    image_filename: str = "",
    ml_confidence: float = 0.0,
    all_predictions: List[dict] = None,
) -> dict:
    """Intelligent monument identification using ML predictions + AI analysis."""
    try:
        client = get_groq_client()

        predictions_detail = ""
        if all_predictions:
            predictions_detail = "\n".join([
                f"  {i+1}. {p['monument_name'].replace('_',' ')} — {p['confidence']*100:.1f}% confidence"
                for i, p in enumerate(all_predictions[:5])
            ])

        # Build geographic clues from top-5 predictions
        geographic_clues = []
        for cat in (top5_categories or []):
            if cat in STATE_MONUMENTS:
                monuments = STATE_MONUMENTS[cat][:4]
                geographic_clues.append(f"  {cat.replace('_',' ')}: {', '.join(monuments)}")
        geographic_info = "\n".join(geographic_clues) if geographic_clues else "  No specific geographic clues from predictions"

        # Build possible monuments list from database
        possible_monuments = ""
        if broad_category in MONUMENT_DATABASE:
            monuments_list = MONUMENT_DATABASE[broad_category]["monuments"]
            possible_monuments = "\n".join([
                f"  - {m['name']} ({m['location']}): {m['characteristics']}"
                for m in monuments_list
            ])

        context_section = ""
        if context_hint:
            context_section = f"""
USER-PROVIDED CONTEXT (HIGH PRIORITY):
"{context_hint}"
If this context names a specific monument, use it directly with high confidence.
"""

        prompt = f"""You are an expert AI system for identifying Indian heritage monuments from images.

{context_section}
ML MODEL OUTPUT:
- Primary category: {broad_category.replace('_',' ')} ({ml_confidence*100:.1f}% confidence)
- Top-5 predictions:
{predictions_detail}

GEOGRAPHIC CLUES FROM PREDICTIONS:
{geographic_info}

KNOWN MONUMENTS IN "{broad_category.replace('_',' ')}":
{possible_monuments if possible_monuments else "  General heritage category"}

IDENTIFICATION STRATEGY:
1. If user context names a monument → use it directly (high confidence)
2. Use primary category + geographic clues to narrow down
3. Cross-reference with known monuments list
4. Consider which monument is most famous/photographed in this category
5. If confidence is very low (<15%), be honest about uncertainty

Return ONLY valid JSON:
{{
  "specific_name": "Exact Monument Name (e.g. Taj Mahal, Mehrangarh Fort, Konark Sun Temple)",
  "confidence_level": "high/medium/low",
  "reasoning": "2-3 sentence explanation of how you identified this monument",
  "visual_clues": "What visual features in this category suggest this specific monument",
  "alternative_possibilities": ["Second most likely monument", "Third most likely"],
  "location": "City, State",
  "category": "{broad_category.replace('_',' ')}",
  "dynasty_period": "Historical period (e.g. Mughal 17th century, Rajput medieval)"
}}"""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage monument identification AI. Be specific — name the exact monument, not just the category. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.2,
            max_tokens=600,   # increased from 500 — needs room for reasoning
        )

        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)

        if m:
            result = json.loads(m.group())
            cl = result.get("confidence_level", "medium").lower()
            if cl not in ("high", "medium", "low"):
                result["confidence_level"] = "medium"
            # If AI just returned the category name, mark as low confidence
            if not result.get("specific_name") or result["specific_name"].replace(" ","_") == broad_category:
                result["specific_name"] = broad_category.replace("_", " ")
                result["confidence_level"] = "low"
            return result

        return {
            "specific_name":             broad_category.replace("_", " "),
            "confidence_level":          "low",
            "reasoning":                 "Could not parse AI identification response.",
            "visual_clues":              "",
            "alternative_possibilities": [],
            "location":                  "India",
            "category":                  broad_category.replace("_", " "),
            "dynasty_period":            "",
        }

    except Exception as e:
        return {
            "specific_name":             broad_category.replace("_", " "),
            "confidence_level":          "low",
            "reasoning":                 f"AI identification error: {str(e)[:80]}",
            "visual_clues":              "",
            "alternative_possibilities": [],
            "location":                  "India",
            "category":                  broad_category.replace("_", " "),
            "dynasty_period":            "",
        }


def get_similar_monuments(monument_name: str) -> List[str]:
    """Return actual similar monument names from the same and related categories."""
    # Map each category to actual famous monuments in that category
    CATEGORY_TO_MONUMENTS = {
        "Forts":                      ["Chittorgarh Fort", "Mehrangarh Fort", "Amber Fort", "Gwalior Fort", "Kumbhalgarh Fort", "Jaisalmer Fort"],
        "Temples":                    ["Konark Sun Temple", "Meenakshi Temple", "Brihadeeswarar Temple", "Khajuraho Temples", "Somnath Temple"],
        "Palaces":                    ["Mysore Palace", "City Palace Jaipur", "Hawa Mahal", "Umaid Bhawan Palace", "Leh Palace"],
        "Mughal_Architecture":        ["Taj Mahal", "Red Fort", "Humayun's Tomb", "Fatehpur Sikri", "Agra Fort"],
        "Monuments_and_Memorials":    ["India Gate", "Gateway of India", "Qutub Minar", "Victoria Memorial", "Charminar"],
        "Buddhist_and_Jain_Heritage": ["Ajanta Caves", "Ellora Caves", "Sanchi Stupa", "Bodh Gaya", "Tawang Monastery"],
        "Archaeological_Sites":       ["Hampi", "Mahabalipuram", "Mohenjo-daro", "Nalanda", "Lothal"],
        "Colonial_Heritage":          ["Victoria Memorial", "Chhatrapati Shivaji Terminus", "Rashtrapati Bhavan", "Cellular Jail"],
        "Ghats_and_Riverfront":       ["Dashashwamedh Ghat", "Har Ki Pauri", "Manikarnika Ghat", "Assi Ghat"],
        "Stepwells_and_Water_Heritage": ["Rani ki Vav", "Chand Baori", "Adalaj Stepwell", "Agrasen ki Baoli"],
        "Museums":                    ["Indian Museum Kolkata", "National Museum Delhi", "Salar Jung Museum", "Albert Hall Museum"],
        "UNESCO_World_Heritage":      ["Taj Mahal", "Hampi", "Ajanta Caves", "Konark Sun Temple", "Khajuraho Temples"],
        "Delhi":                      ["Red Fort", "Qutub Minar", "India Gate", "Humayun's Tomb", "Lotus Temple"],
        "Karnataka":                  ["Hampi", "Mysore Palace", "Badami Caves", "Pattadakal", "Belur Temple"],
        "Odisha":                     ["Konark Sun Temple", "Jagannath Temple Puri", "Lingaraja Temple", "Udayagiri Caves"],
        "Madhya_Pradesh":             ["Khajuraho Temples", "Sanchi Stupa", "Gwalior Fort", "Orchha Fort"],
        "Punjab":                     ["Golden Temple", "Jallianwala Bagh", "Wagah Border", "Anandpur Sahib"],
        "Ladakh":                     ["Hemis Monastery", "Thiksey Monastery", "Leh Palace", "Pangong Lake"],
        "Kerela":                     ["Padmanabhaswamy Temple", "Mattancherry Palace", "Bekal Fort", "Thrissur Pooram"],
        "Andaman_and_Nicobar_Islands": ["Cellular Jail", "Ross Island", "Baratang Limestone Caves"],
    }

    # Find related categories
    RELATED = {
        "Forts":                      ["Forts", "Palaces", "Mughal_Architecture"],
        "Temples":                    ["Temples", "Buddhist_and_Jain_Heritage", "UNESCO_World_Heritage"],
        "Palaces":                    ["Palaces", "Forts", "Mughal_Architecture"],
        "Mughal_Architecture":        ["Mughal_Architecture", "Forts", "Palaces"],
        "Monuments_and_Memorials":    ["Monuments_and_Memorials", "Colonial_Heritage", "Delhi"],
        "Buddhist_and_Jain_Heritage": ["Buddhist_and_Jain_Heritage", "Archaeological_Sites", "UNESCO_World_Heritage"],
        "Archaeological_Sites":       ["Archaeological_Sites", "UNESCO_World_Heritage", "Buddhist_and_Jain_Heritage"],
        "Colonial_Heritage":          ["Colonial_Heritage", "Museums", "Monuments_and_Memorials"],
        "Ghats_and_Riverfront":       ["Ghats_and_Riverfront", "Stepwells_and_Water_Heritage"],
        "Stepwells_and_Water_Heritage": ["Stepwells_and_Water_Heritage", "Archaeological_Sites"],
        "Museums":                    ["Museums", "Colonial_Heritage"],
        "UNESCO_World_Heritage":      ["UNESCO_World_Heritage", "Archaeological_Sites", "Temples"],
    }

    related_cats = RELATED.get(monument_name, [monument_name])
    similar = []
    seen = set()
    for cat in related_cats:
        for m in CATEGORY_TO_MONUMENTS.get(cat, []):
            if m not in seen:
                similar.append(m)
                seen.add(m)
    return similar[:6]


def generate_video_summary(monument_summary: dict, video_url: str = "") -> str:
    """Generate a human-readable AI summary of what was found in the video."""
    try:
        client = get_groq_client()
        monuments_list = [
            f"- {name.replace('_', ' ')}: appeared {info['occurrences']} times "
            f"(avg confidence: {info['avg_confidence']*100:.1f}%)"
            for name, info in monument_summary.items()
        ]
        monuments_text = "\n".join(monuments_list) if monuments_list else "No monuments detected."
        prompt = f"""A YouTube video about Indian heritage was analyzed.
Monuments detected:
{monuments_text}

Write a concise, engaging 3-4 sentence summary for a tourist/student."""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an enthusiastic Indian heritage guide writing video summaries."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.6,
            max_tokens=300,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        detected = list(monument_summary.keys())
        return f"This video features {len(detected)} Indian heritage categories: {', '.join(detected[:3])}."


def _get_nearby_sync(monument_name: str, location: str) -> List[dict]:
    """Synchronous helper for nearby monuments — safe to call via asyncio.to_thread."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage travel guide.
Monument: "{monument_name}"
Location: "{location or 'India'}"
List the 6 most notable nearby Indian heritage monuments/sites.
Return ONLY valid JSON:
{{
  "nearby": [
    {{
      "name": "Monument Name",
      "distance": "X km away",
      "travel_time": "Y hours by road",
      "category": "Fort/Temple/Palace/etc.",
      "why_visit": "One sentence reason to visit",
      "location": "City, State"
    }}
  ]
}}"""
        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage travel guide. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.3,
            max_tokens=500,   # reduced from 700
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group()).get("nearby", [])
        return []
    except Exception:
        return []


# ── API Endpoints ─────────────────────────────────────────────────────────────

@app.get("/", response_model=HealthResponse)
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status"      : "healthy" if model is not None else "model_not_loaded",
        "model_loaded": model is not None,
        "num_classes" : len(CLASS_NAMES),
        "timestamp"   : datetime.now().isoformat(),
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_monument(
    file: UploadFile = File(...),
    include_info: bool = Form(True),
    include_similar: bool = Form(True),
    context_hint: str = Form(""),
):
    if model is None:
        raise HTTPException(503, "Model not loaded. Please ensure the trained model is in the checkpoints/ folder.")

    # ── Validate file type ────────────────────────────────────────────────────
    allowed_types = {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/gif"}
    if file.content_type and file.content_type.lower() not in allowed_types:
        raise HTTPException(400, f"Invalid file type: {file.content_type}. Please upload a JPG, PNG, or WEBP image.")

    try:
        contents = await file.read()

        # ── Validate file size (max 15MB) ─────────────────────────────────────
        if len(contents) > 15 * 1024 * 1024:
            raise HTTPException(400, "Image too large. Please upload an image smaller than 15MB.")

        # ── Validate it's actually an image ───────────────────────────────────
        try:
            image = Image.open(io.BytesIO(contents))
            image.verify()   # raises if not a valid image
            image = Image.open(io.BytesIO(contents))  # re-open after verify
        except Exception:
            raise HTTPException(400, "Invalid image file. Please upload a valid JPG, PNG, or WEBP image.")

        # ── Store image dimensions for context ────────────────────────────────
        img_width, img_height = image.size
        img_mode = image.mode

        arr  = preprocess_image(image)
        preds = model.predict(arr, verbose=0)[0]
        top5_idx = np.argsort(preds)[-5:][::-1]

        top5 = [
            {"monument_name": get_class_name(i), "confidence": round(float(preds[i]), 4)}
            for i in top5_idx
        ]

        top_name   = top5[0]["monument_name"]
        top_conf   = top5[0]["confidence"]
        top5_names = [t["monument_name"] for t in top5]

        # ── Run all 3 Groq calls in PARALLEL ─────────────────────────────────
        async def run_identification():
            return await asyncio.to_thread(
                identify_specific_monument,
                top_name, context_hint, top5_names,
                file.filename or "", top_conf, top5,
            )

        # We need identification result first to know which monument to fetch info for
        # So: identification runs first, then info + nearby run in parallel
        specific_result = await run_identification()
        specific_name   = specific_result.get("specific_name", top_name)
        info_name       = specific_name if specific_result.get("confidence_level") in ("high", "medium") else top_name
        location_hint   = specific_result.get("location", "India")

        # ── Parallel: monument info + nearby monuments ─────────────────────────
        async def fetch_info():
            if not include_info:
                return {}
            return await asyncio.to_thread(get_monument_info, info_name)

        async def fetch_nearby():
            try:
                return await asyncio.to_thread(_get_nearby_sync, specific_name, location_hint)
            except Exception:
                return []

        hist_info_dict, nearby = await asyncio.gather(fetch_info(), fetch_nearby())

        hist_info = json.dumps({
            **hist_info_dict,
            "specific_identification": specific_result,
            "image_info": {
                "width":    img_width,
                "height":   img_height,
                "filename": file.filename or "uploaded_image",
            },
        }) if include_info else None

        similar = get_similar_monuments(top_name) if include_similar else []

        return {
            "monument_name"     : top_name,
            "specific_monument" : specific_name,
            "confidence"        : top_conf,
            "top_5_predictions" : top5,
            "historical_info"   : hist_info,
            "similar_monuments" : similar,
            "nearby_monuments"  : nearby,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Prediction error: {str(e)}")


@app.post("/identify-specific")
async def identify_specific_endpoint(req: IdentifyRequest):
    result = identify_specific_monument(
        broad_category=req.broad_category,
        context_hint=req.context_hint or "",
        top5_categories=req.top5_categories or [],
    )
    if result.get("confidence_level") in ("high", "medium"):
        result["monument_info"] = get_monument_info(result["specific_name"])
    return result


@app.post("/chat")
async def chat_with_monument(req: ChatRequest):
    # Validate message
    if not req.message or not req.message.strip():
        raise HTTPException(400, "Message cannot be empty")

    client = get_groq_client()

    # ── Build rich system prompt with monument context ────────────────────────
    base_prompt = """You are Virasat AI — an expert Indian heritage guide with deep knowledge of all Indian monuments, temples, forts, palaces, caves, stepwells, ghats, and archaeological sites.

RESPONSE RULES (follow strictly):
1. Give accurate, specific, factual answers — include real dates, names, dimensions, dynasties
2. No markdown symbols — no **, no ##, no *, no backticks
3. For numbered lists use: 1. 2. 3. format with a line break between each item
4. For paragraphs, separate with a blank line
5. Keep answers focused and complete — never cut off mid-sentence
6. If asked about entry fees, timings, or travel — give real approximate values
7. If asked something NOT about Indian heritage — say: "I specialize in Indian heritage. Let me redirect you — [suggest a related heritage topic]"
8. Always end factual answers with one genuinely interesting follow-up fact or question

KNOWLEDGE AREAS:
- All UNESCO World Heritage Sites in India (42 sites)
- Mughal architecture: Taj Mahal, Red Fort, Humayun's Tomb, Fatehpur Sikri, Agra Fort
- Rajput forts: Chittorgarh, Mehrangarh, Amber, Kumbhalgarh, Jaisalmer, Gwalior
- South Indian temples: Meenakshi, Brihadeeswarar, Konark, Mahabalipuram, Hampi
- Buddhist/Jain heritage: Ajanta, Ellora, Sanchi, Bodh Gaya, Nalanda
- Colonial heritage: Victoria Memorial, CST Mumbai, Rashtrapati Bhavan
- Ghats: Varanasi, Haridwar, Rishikesh
- Stepwells: Rani ki Vav, Chand Baori, Adalaj
- Northeast India: Tawang, Kaziranga, Ziro Valley
- Practical travel: entry fees, timings, best seasons, how to reach, photography tips"""

    # ── Inject monument-specific facts when context is set ────────────────────
    if req.monument_context:
        monument_name = req.monument_context.replace('_', ' ')
        # Fetch real facts about this monument to ground the AI
        try:
            monument_facts = await asyncio.to_thread(get_monument_info, monument_name)
            facts_text = ""
            if monument_facts and isinstance(monument_facts, dict):
                fact_lines = []
                if monument_facts.get("location"):
                    fact_lines.append(f"Location: {monument_facts['location']}")
                if monument_facts.get("built_year"):
                    fact_lines.append(f"Built: {monument_facts['built_year']}")
                if monument_facts.get("built_by"):
                    fact_lines.append(f"Built by: {monument_facts['built_by']}")
                if monument_facts.get("architecture_style"):
                    fact_lines.append(f"Architecture: {monument_facts['architecture_style']}")
                if monument_facts.get("unesco_status"):
                    fact_lines.append(f"UNESCO: {monument_facts['unesco_status']}")
                if monument_facts.get("brief_history"):
                    fact_lines.append(f"History: {monument_facts['brief_history']}")
                if monument_facts.get("interesting_facts"):
                    facts = monument_facts["interesting_facts"]
                    if isinstance(facts, list):
                        fact_lines.append(f"Key facts: {' | '.join(facts[:3])}")
                if fact_lines:
                    facts_text = "\n".join(fact_lines)

            base_prompt += f"""

CURRENT MONUMENT CONTEXT: {monument_name}
The user has just identified or is discussing this monument. You have these verified facts:
{facts_text if facts_text else f"This is {monument_name}, an important Indian heritage site."}

Use these facts as ground truth. Answer all questions specifically about {monument_name}.
When the user asks general questions, relate them back to {monument_name} where relevant."""
        except Exception:
            base_prompt += f"\n\nCurrent monument being discussed: {monument_name}"

    # ── Build message list ────────────────────────────────────────────────────
    messages_list = [{"role": "system", "content": base_prompt}]

    # Add conversation history (validated)
    if req.history:
        for msg in req.history[-14:]:   # last 14 = 7 exchanges
            role    = msg.get("role", "")
            content = msg.get("content", "")
            if role in ("user", "assistant") and content and content.strip():
                messages_list.append({"role": role, "content": content.strip()})

    # Add current message
    messages_list.append({"role": "user", "content": req.message.strip()})

    # ── Stream response ───────────────────────────────────────────────────────
    async def stream_response() -> AsyncGenerator[str, None]:
        try:
            stream = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages_list,
                temperature=0.4,      # lower = more factual, less hallucination
                max_tokens=1200,
                stream=True,
                top_p=0.9,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield f"data: {json.dumps({'content': delta.content})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            error_msg = str(e)
            print(f"Chat stream error: {error_msg}")
            yield f"data: {json.dumps({'error': error_msg})}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/process-youtube")
async def process_youtube_video(
    youtube_url: str = Form(...),
    fps: int = Form(1),
    max_frames: int = Form(90),
    confidence_threshold: float = Form(0.15),
    video_title: str = Form(""),
):
    if model is None:
        raise HTTPException(503, "Model not loaded. Please ensure the trained model is in the checkpoints/ folder.")

    valid_prefixes = (
        'https://www.youtube.com/', 'https://youtu.be/',
        'http://www.youtube.com/',  'http://youtu.be/',
        'https://youtube.com/',     'http://youtube.com/',
    )
    if not any(youtube_url.startswith(p) for p in valid_prefixes):
        raise HTTPException(400, "Invalid YouTube URL. Please provide a valid YouTube video URL (youtube.com, youtu.be, or YouTube Shorts).")

    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from youtube_processor import YouTubeProcessor

        processor             = YouTubeProcessor()
        processor.model       = model
        processor.class_names = CLASS_NAMES
        processor.img_size    = IMG_SIZE

        results = await asyncio.to_thread(
            processor.process_youtube_url,
            youtube_url, fps, max_frames, confidence_threshold,
        )

        if "error" in results:
            raise HTTPException(400, results["error"])

        video_metadata   = results.get("video_metadata", {})
        effective_title  = video_metadata.get("title", "") or video_title or ""
        full_context     = video_metadata.get("full_context", effective_title)
        monument_summary = results.get("monument_summary", {})
        frame_detections = results.get("frame_detections", [])
        video_info       = results.get("video_info", {})
        conf_dist        = results.get("confidence_distribution", {})

        print(f"Processing: '{effective_title}' | {len(frame_detections)} detections | {len(monument_summary)} categories")

        primary_monument_info = None
        if effective_title:
            try:
                client = get_groq_client()
                title_prompt = f"""You are an expert Indian heritage monument identifier and content validator.

VIDEO TITLE: "{effective_title}"
VIDEO URL: {youtube_url}
VIDEO DESCRIPTION (first 300 chars): "{video_metadata.get('description', '')[:300]}"
TAGS: {', '.join(video_metadata.get('tags', [])[:8])}

TASK 1 - VALIDATION: Is this video about Indian heritage?
TASK 2 - IDENTIFICATION: Identify the PRIMARY specific monument.

Return ONLY valid JSON:
{{
  "is_indian_heritage": true or false,
  "rejection_reason": "Brief reason if not Indian heritage",
  "primary_monument": "Exact specific monument name",
  "location": "City, State",
  "state": "State name only",
  "category": "Fort/Temple/Palace/Cave/Stepwell/Ghat/Museum/Stupa/Memorial/etc.",
  "dynasty_period": "Historical period (e.g. Mughal, Rajput, Chola, British Colonial)",
  "confidence": "high/medium/low",
  "reasoning": "Why you identified this monument"
}}"""
                title_resp = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert Indian heritage identifier. Be specific about monument names. Return valid JSON only."},
                        {"role": "user",   "content": title_prompt},
                    ],
                    temperature=0.1,
                    max_tokens=500,
                )
                title_content = title_resp.choices[0].message.content.strip()
                tm = re.search(r"\{.*\}", title_content, re.DOTALL)
                if tm:
                    primary_monument_info = json.loads(tm.group())
                    print(f"Heritage: {primary_monument_info.get('is_indian_heritage')} | Monument: {primary_monument_info.get('primary_monument')}")
                    if primary_monument_info.get("is_indian_heritage") == False:
                        raise HTTPException(
                            status_code=422,
                            detail={
                                "error_type":  "not_indian_heritage",
                                "message":     "This video does not belong to the class of Indian Heritage or Monuments.",
                                "reason":      primary_monument_info.get("rejection_reason", "Not Indian heritage content."),
                                "video_title": effective_title,
                            }
                        )
            except HTTPException:
                raise
            except Exception as e:
                print(f"Title identification error: {e}")

        scenes = []
        current_scene = None
        for detection in frame_detections:
            monument   = detection.get("smoothed_name") or detection["predictions"][0]["monument_name"]
            timestamp  = detection["timestamp"]
            confidence = detection["predictions"][0]["confidence"]
            if current_scene and current_scene["monument"] == monument:
                current_scene["end_time"] = timestamp
                current_scene["frames"].append(detection)
                n = len(current_scene["frames"])
                current_scene["avg_confidence"] = (current_scene["avg_confidence"] * (n - 1) + confidence) / n
            else:
                if current_scene:
                    scenes.append(current_scene)
                current_scene = {
                    "monument": monument, "start_time": timestamp, "end_time": timestamp,
                    "frames": [detection], "avg_confidence": confidence, "duration": 0,
                }
        if current_scene:
            scenes.append(current_scene)
        for scene in scenes:
            scene["duration"] = round(scene["end_time"] - scene["start_time"], 1)
        scenes = [s for s in scenes if s["duration"] >= 1.0 or len(scenes) <= 3]
        results["scenes"] = scenes

        specific_identifications = {}
        monument_details         = {}
        primary_name = primary_monument_info.get("primary_monument", "") if primary_monument_info else ""
        primary_loc  = primary_monument_info.get("location", "India")    if primary_monument_info else "India"

        # ── Parallel: identify all ML categories at once ──────────────────────
        broad_cats = list(monument_summary.keys())[:5]  # top 5 only (was 8)

        async def identify_one(broad_cat):
            top5_for_cat = [broad_cat] + [k for k in monument_summary.keys() if k != broad_cat][:4]
            return broad_cat, await asyncio.to_thread(
                identify_specific_monument, broad_cat, full_context, top5_for_cat, "",
                monument_summary[broad_cat]["avg_confidence"],
                [{"monument_name": k, "confidence": v["avg_confidence"]} for k, v in monument_summary.items()],
            )

        id_results = await asyncio.gather(*[identify_one(cat) for cat in broad_cats])
        for broad_cat, spec in id_results:
            specific_identifications[broad_cat] = spec

        # ── Parallel: fetch monument info for high/medium confidence ones ─────
        async def fetch_info_if_needed(broad_cat, spec):
            if spec.get("confidence_level") in ("high", "medium"):
                return broad_cat, await asyncio.to_thread(get_monument_info, spec["specific_name"])
            return broad_cat, None

        info_results = await asyncio.gather(*[
            fetch_info_if_needed(cat, spec)
            for cat, spec in specific_identifications.items()
        ])
        for broad_cat, info in info_results:
            if info:
                monument_details[broad_cat] = info

        # ── Inject title-identified monument + fetch its info ─────────────────
        if primary_monument_info and primary_name:
            primary_cat = primary_monument_info.get("category", "Heritage")
            title_key   = f"_title_{primary_cat}"
            monument_summary[title_key] = {
                "occurrences": results.get("total_frames", 60), "avg_confidence": 0.95,
                "max_confidence": 0.95, "timestamps": [], "source": "video_title",
            }
            specific_identifications[title_key] = {
                "specific_name": primary_name, "confidence_level": "high",
                "reasoning": f"Identified from video title: '{effective_title}'",
                "alternative_possibilities": [], "location": primary_loc,
                "category": primary_cat,
                "dynasty_period": primary_monument_info.get("dynasty_period", ""),
            }
            monument_details[title_key] = await asyncio.to_thread(get_monument_info, primary_name)

        results["specific_identifications"] = specific_identifications
        results["monument_details"]         = monument_details
        results["primary_monument"]         = primary_monument_info
        results["detections_count"]         = len(frame_detections)

        monument_name_label = primary_name or "the monument shown in this video"
        scenes_for_journey  = scenes[:12]

        # ── Build shared context strings ──────────────────────────────────────
        ml_summary_lines = []
        for cat, info in list(monument_summary.items())[:6]:
            if not cat.startswith("_title_"):
                spec = specific_identifications.get(cat, {})
                name = spec.get("specific_name", cat.replace("_", " "))
                ml_summary_lines.append(
                    f"  - {name} ({cat.replace('_',' ')}): {info['occurrences']} frames, avg {info['avg_confidence']*100:.0f}%"
                )
        scenes_text = "\n".join([
            f"  Scene {i+1}: {s['start_time']:.0f}s-{s['end_time']:.0f}s ({s['duration']:.0f}s) - {s['monument'].replace('_',' ')} [{s['avg_confidence']*100:.0f}%]"
            for i, s in enumerate(scenes[:8])
        ]) or "  No scenes detected"

        scene_list_for_journey = [
            f"Stop {i+1}: {s['start_time']:.0f}s-{s['end_time']:.0f}s ({s['duration']:.0f}s) | ML: {s['monument'].replace('_',' ')} | Conf: {s['avg_confidence']*100:.0f}%"
            for i, s in enumerate(scenes_for_journey)
        ]

        dynasty = primary_monument_info.get('dynasty_period', 'Unknown') if primary_monument_info else 'Unknown'

        # ── Parallel: run insights + journey generation simultaneously ─────────
        async def generate_insights():
            try:
                client = get_groq_client()
                mn = monument_name_label  # short alias
                prompt = f"""You are an expert Indian heritage video analyst and historian.

VIDEO: "{effective_title}"
Channel: {video_metadata.get('channel','Unknown')} | Duration: {video_metadata.get('duration_str','?')}
PRIMARY MONUMENT: {primary_name or 'Unknown'}
Location: {primary_loc} | Dynasty/Period: {dynasty}

ML FRAME ANALYSIS ({results.get('total_frames',0)} frames analyzed):
{chr(10).join(ml_summary_lines) or '  No ML detections'}
Confidence distribution: High={conf_dist.get('high',0)} Medium={conf_dist.get('medium',0)} Low={conf_dist.get('low',0)} Avg={conf_dist.get('avg',0)*100:.1f}%

TASK: Generate accurate, specific insights about "{mn}".
Use REAL historical facts — real dates, real dimensions, real events.
The video title is the ground truth for which monument this is about.

Return ONLY valid JSON (no extra text):
{{
  "video_summary": "3-4 sentences describing what this video shows about {mn} — be specific about what viewers see",
  "key_highlights": [
    "Real historical fact about {mn} with specific date or number",
    "Specific architectural feature or construction detail of {mn}",
    "Cultural or religious significance of {mn}",
    "UNESCO or recognition status of {mn}",
    "Unique or surprising fact about {mn}"
  ],
  "journey_description": "Describe the visual journey through {mn} that this video takes the viewer on",
  "educational_value": "What students and tourists will learn from this video about {mn}",
  "recommended_for": "Who should watch this — tourists planning to visit, history students, architecture enthusiasts, etc.",
  "best_moments": [
    "Most visually stunning moment in the video",
    "Most historically informative moment in the video"
  ],
  "cultural_significance": "Why {mn} is important to Indian heritage, culture, and national identity",
  "visitor_tips": "3-4 practical tips for someone planning to visit {mn}",
  "architecture_style": "Specific architectural style, materials, and distinctive visual features of {mn}"
}}"""
                resp = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert Indian heritage historian and video analyst. Generate accurate, specific, factual insights using real historical data. Never fabricate facts. Return valid JSON only."},
                        {"role": "user",   "content": prompt},
                    ],
                    temperature=0.3,
                    max_tokens=1100,
                )
                content = resp.choices[0].message.content.strip()
                m = re.search(r"\{.*\}", content, re.DOTALL)
                if m:
                    return json.loads(m.group())
                return None
            except Exception as e:
                print(f"Insights error: {e}")
                return None

        async def generate_journey():
            if not scenes_for_journey:
                return []
            try:
                client = get_groq_client()
                n_stops = len(scenes_for_journey)
                mn = primary_name or "the monument"
                prompt = f"""You are a documentary narrator creating a heritage video journey timeline.

VIDEO: "{effective_title}"
MONUMENT: {mn}
LOCATION: {primary_loc}
DYNASTY/PERIOD: {dynasty}

ML-DETECTED SCENES (timestamps from actual video):
{chr(10).join(scene_list_for_journey)}

TASK: For each of the {n_stops} scenes above, describe what part of {mn} is likely being shown.
Think like a documentary narrator — what would a camera show at each timestamp?
Use your knowledge of {mn}'s actual physical layout, features, and typical heritage video coverage.

Return ONLY valid JSON with exactly {n_stops} stops:
{{
  "journey_stops": [
    {{
      "sequence": 1,
      "title": "Specific descriptive title (e.g. Main Entrance Gate, Inner Courtyard, Carved Pillars)",
      "description": "One vivid sentence describing exactly what the viewer sees at this moment",
      "aspect": "architecture",
      "highlight": false
    }}
  ]
}}
Valid aspect values: architecture, history, culture, landscape, detail, overview
Set highlight to true for the 2-3 most important/visually stunning stops."""
                resp = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "Expert heritage documentary narrator. Be specific about the monument's actual features. Return valid JSON only."},
                        {"role": "user",   "content": prompt},
                    ],
                    temperature=0.5,
                    max_tokens=1000,
                )
                content = resp.choices[0].message.content.strip()
                m = re.search(r"\{.*\}", content, re.DOTALL)
                if m:
                    stops = json.loads(m.group()).get("journey_stops", [])
                    # Validate each stop has required fields
                    valid_aspects = {"architecture", "history", "culture", "landscape", "detail", "overview"}
                    for stop in stops:
                        if stop.get("aspect") not in valid_aspects:
                            stop["aspect"] = "overview"
                        stop["highlight"] = bool(stop.get("highlight", False))
                    return stops
                return []
            except Exception as e:
                print(f"Journey error: {e}")
                return []

        # Run both in parallel — saves ~5-8 seconds
        insights_data, ai_stops = await asyncio.gather(
            generate_insights(),
            generate_journey(),
        )

        # Apply insights
        if insights_data:
            results["ai_insights"] = insights_data
        else:
            # Meaningful fallback using monument info from monument_details
            primary_details = monument_details.get(f"_title_{primary_monument_info.get('category','Heritage') if primary_monument_info else ''}", {})
            results["ai_insights"] = {
                "video_summary": (
                    f"This video explores {monument_name_label}, "
                    f"{'a UNESCO World Heritage Site and ' if primary_details.get('unesco_status','').lower().startswith('unesco') else ''}"
                    f"one of India's most significant heritage monuments. "
                    f"The ML model analyzed {results.get('total_frames', 0)} frames and detected "
                    f"{len([k for k in monument_summary if not k.startswith('_title_')])} heritage categories."
                ),
                "key_highlights": [
                    f"Primary monument: {monument_name_label}",
                    f"Location: {primary_loc}",
                    f"Dynasty/Period: {dynasty}" if dynasty and dynasty != 'Unknown' else f"Frames analyzed: {results.get('total_frames', 0)}",
                ],
                "cultural_significance": f"{monument_name_label} is an important part of India's rich cultural and architectural heritage.",
                "visitor_tips": f"Visit {monument_name_label} during the cooler months (October to March) for the best experience.",
            }

        # Build journey from AI stops
        journey = []
        for i, scene in enumerate(scenes_for_journey):
            ai_stop = ai_stops[i] if i < len(ai_stops) else {}
            journey.append({
                "sequence":     i + 1,
                "monument":     primary_name or scene["monument"].replace("_", " "),
                "title":        ai_stop.get("title") or f"Scene {i+1} — {scene['monument'].replace('_',' ')}",
                "description":  ai_stop.get("description", ""),
                "aspect":       ai_stop.get("aspect", "overview"),
                "highlight":    bool(ai_stop.get("highlight", False)),
                "category":     scene["monument"],
                "start_time":   scene["start_time"],
                "end_time":     scene["end_time"],
                "duration":     scene["duration"],
                "confidence":   round(scene["avg_confidence"], 4),
                "location":     primary_loc,
                "frames_count": len(scene.get("frames", [])),
            })

        results["monument_journey"]        = journey
        results["video_info"]              = video_info
        results["confidence_distribution"] = conf_dist
        return results

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"YouTube processing error: {traceback.format_exc()}")
        raise HTTPException(500, f"Video processing error: {str(e)}")


@app.get("/monuments")
async def list_monuments():
    return {"total": len(CLASS_NAMES), "monuments": CLASS_NAMES}


@app.get("/monument/{monument_name}")
async def get_monument_details(monument_name: str):
    return {
        "monument_name"    : monument_name,
        "information"      : get_monument_info(monument_name),
        "similar_monuments": get_similar_monuments(monument_name),
    }


# ── Nearby Monuments (Groq AI) ────────────────────────────────────────────────

class NearbyRequest(BaseModel):
    monument_name: str
    location: Optional[str] = ""

@app.post("/nearby-monuments")
async def get_nearby_monuments(req: NearbyRequest):
    """Use Groq AI to find nearby monuments with distances and travel info."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage travel guide.

Monument: "{req.monument_name}"
Location: "{req.location or 'India'}"

List the 6 most notable nearby Indian heritage monuments/sites that a tourist visiting "{req.monument_name}" should also visit.
Include actual approximate distances and brief travel tips.

Return ONLY valid JSON:
{{
  "nearby": [
    {{
      "name": "Monument Name",
      "distance": "X km away",
      "travel_time": "Y hours by road",
      "category": "Fort/Temple/Palace/etc.",
      "why_visit": "One sentence reason to visit",
      "location": "City, State"
    }}
  ],
  "travel_tip": "General travel tip for visiting this region"
}}"""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage travel guide. Return valid JSON only with accurate distances."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.3,
            max_tokens=800,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        return {"nearby": [], "travel_tip": ""}
    except Exception as e:
        return {"nearby": [], "travel_tip": f"Error: {str(e)[:80]}"}


# ── Compare Monuments (Groq AI) ───────────────────────────────────────────────

class CompareRequest(BaseModel):
    monument1: str
    monument2: str

@app.post("/compare-monuments")
async def compare_monuments(req: CompareRequest):
    """Deep AI comparison of two Indian heritage monuments."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage historian and architect.

Compare these two Indian heritage monuments in detail:
Monument 1: "{req.monument1}"
Monument 2: "{req.monument2}"

Provide a comprehensive, factual comparison covering all aspects.

Return ONLY valid JSON:
{{
  "monument1": {{
    "name": "{req.monument1}",
    "location": "City, State",
    "built_year": "Year/Period",
    "built_by": "Builder/Dynasty",
    "architecture": "Style",
    "material": "Primary material used",
    "unesco": "Yes/No",
    "height_or_size": "Dimensions",
    "significance": "Historical significance in 2 sentences",
    "unique_feature": "Most unique feature",
    "best_time": "Best time to visit",
    "entry_fee": "Approximate entry fee",
    "visitors_per_year": "Approximate annual visitors"
  }},
  "monument2": {{
    "name": "{req.monument2}",
    "location": "City, State",
    "built_year": "Year/Period",
    "built_by": "Builder/Dynasty",
    "architecture": "Style",
    "material": "Primary material used",
    "unesco": "Yes/No",
    "height_or_size": "Dimensions",
    "significance": "Historical significance in 2 sentences",
    "unique_feature": "Most unique feature",
    "best_time": "Best time to visit",
    "entry_fee": "Approximate entry fee",
    "visitors_per_year": "Approximate annual visitors"
  }},
  "comparison": {{
    "similarities": ["Similarity 1", "Similarity 2", "Similarity 3"],
    "differences": ["Key difference 1", "Key difference 2", "Key difference 3"],
    "which_older": "Which monument is older and by how many years",
    "architectural_contrast": "How their architectural styles differ",
    "cultural_contrast": "How they represent different aspects of Indian culture",
    "verdict_history": "Which is more historically significant and why",
    "verdict_architecture": "Which is more architecturally impressive and why",
    "verdict_tourism": "Which is better for tourists and why",
    "combined_visit": "Can both be visited together? Travel advice"
  }},
  "fun_facts": ["Interesting fact about {req.monument1}", "Interesting fact about {req.monument2}", "A surprising connection between them if any"]
}}"""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage historian. Provide accurate, detailed comparisons. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1500,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        raise HTTPException(500, "Could not parse comparison response")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Comparison error: {str(e)}")


# ── Heritage Quiz (Groq AI) ───────────────────────────────────────────────────

class QuizRequest(BaseModel):
    monument_name: str
    difficulty: Optional[str] = "medium"   # easy / medium / hard
    num_questions: Optional[int] = 5

@app.post("/heritage-quiz")
async def generate_heritage_quiz(req: QuizRequest):
    """Generate an interactive quiz about a monument using Groq AI."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage educator creating a quiz about "{req.monument_name}".

Difficulty: {req.difficulty}
Number of questions: {req.num_questions}

Create {req.num_questions} multiple-choice questions about "{req.monument_name}".
Questions should cover: history, architecture, builder, year, UNESCO status, interesting facts, location.
Difficulty "{req.difficulty}" means:
- easy: basic facts (location, who built it, approximate year)
- medium: architectural details, historical events, cultural significance
- hard: specific dates, lesser-known facts, architectural terminology

Return ONLY valid JSON:
{{
  "monument": "{req.monument_name}",
  "difficulty": "{req.difficulty}",
  "questions": [
    {{
      "id": 1,
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": 0,
      "explanation": "Why this answer is correct — 1-2 sentences with interesting context",
      "category": "history/architecture/culture/geography/facts"
    }}
  ],
  "fun_fact": "One amazing fact about {req.monument_name} that most people don't know"
}}"""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage educator. Create accurate, engaging quiz questions. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.5,
            max_tokens=1200,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        raise HTTPException(500, "Could not parse quiz response")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Quiz generation error: {str(e)}")


# ── Heritage Story / Virtual Tour (Groq AI) ───────────────────────────────────

class StoryRequest(BaseModel):
    monument_name: str
    style: Optional[str] = "narrative"   # narrative / documentary / poetic

@app.post("/monument-story")
async def get_monument_story(req: StoryRequest):
    """Generate an immersive storytelling experience for a monument."""
    try:
        client = get_groq_client()
        prompt = f"""You are a master storyteller and Indian heritage expert creating an immersive virtual tour of "{req.monument_name}".

Style: {req.style}
- narrative: First-person storytelling as if walking through the monument
- documentary: David Attenborough-style documentary narration
- poetic: Lyrical, evocative prose with cultural depth

Create a rich, immersive story about "{req.monument_name}" that transports the reader there.

Return ONLY valid JSON:
{{
  "monument": "{req.monument_name}",
  "style": "{req.style}",
  "title": "Evocative title for this story",
  "opening": "Opening paragraph — set the scene dramatically (3-4 sentences)",
  "chapters": [
    {{
      "title": "Chapter title (e.g. The Grand Entrance, The Inner Sanctum, etc.)",
      "content": "2-3 sentences of immersive description",
      "historical_note": "One historical fact woven into the narrative",
      "sensory_detail": "What you see/hear/feel at this spot"
    }}
  ],
  "closing": "Closing reflection on the monument's legacy (2-3 sentences)",
  "visitor_tip": "One practical tip for visiting this monument",
  "best_photo_spot": "Best photography spot and why",
  "hidden_gem": "A lesser-known feature most visitors miss"
}}
Create exactly 4 chapters covering different parts/aspects of the monument."""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a master storyteller and Indian heritage expert. Create vivid, accurate, immersive content. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1400,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        raise HTTPException(500, "Could not parse story response")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Story generation error: {str(e)}")


# ── Travel Itinerary (Groq AI) ────────────────────────────────────────────────

class ItineraryRequest(BaseModel):
    monument_name: str
    location: Optional[str] = ""
    days: Optional[int] = 3

@app.post("/travel-itinerary")
async def generate_travel_itinerary(req: ItineraryRequest):
    """Generate a complete travel itinerary around a monument."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage travel planner.

Primary Monument: "{req.monument_name}"
Location: "{req.location or 'India'}"
Trip Duration: {req.days} days

Create a detailed {req.days}-day travel itinerary centered around "{req.monument_name}".
Include nearby monuments, local food, best times, practical tips.

Return ONLY valid JSON:
{{
  "trip_title": "Catchy title for this heritage trip",
  "base_city": "Best city to stay in",
  "best_season": "Best season/months to visit",
  "days": [
    {{
      "day": 1,
      "theme": "Day theme (e.g. The Mughal Grandeur)",
      "morning": {{
        "activity": "What to do",
        "monument": "Monument/place name",
        "duration": "Time needed",
        "tip": "Practical tip"
      }},
      "afternoon": {{
        "activity": "What to do",
        "monument": "Monument/place name",
        "duration": "Time needed",
        "tip": "Practical tip"
      }},
      "evening": {{
        "activity": "What to do",
        "place": "Place name",
        "tip": "Practical tip"
      }},
      "local_food": "Must-try local dish or restaurant"
    }}
  ],
  "practical_info": {{
    "how_to_reach": "Best way to reach the base city",
    "local_transport": "How to get around",
    "budget_estimate": "Approximate budget per person",
    "must_carry": ["Item 1", "Item 2", "Item 3"],
    "avoid": "What to avoid or be careful about"
  }},
  "heritage_highlights": ["Top highlight 1", "Top highlight 2", "Top highlight 3"]
}}"""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage travel planner. Provide accurate, practical itineraries. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.4,
            max_tokens=1500,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        raise HTTPException(500, "Could not parse itinerary response")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Itinerary generation error: {str(e)}")


# ── Heritage Timeline (Groq AI) ───────────────────────────────────────────────

class TimelineRequest(BaseModel):
    monument_name: str

@app.post("/heritage-timeline")
async def get_heritage_timeline(req: TimelineRequest):
    """Generate a historical timeline for a monument."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian historian creating a historical timeline for "{req.monument_name}".

Return ONLY valid JSON:
{{
  "monument": "{req.monument_name}",
  "era": "Historical era/period (e.g. Mughal Empire, Chola Dynasty)",
  "timeline": [
    {{
      "year": "Year or period (e.g. 1632, 1192-1198, 3rd century BCE)",
      "event": "What happened",
      "significance": "Why this matters",
      "category": "construction/battle/renovation/discovery/recognition/cultural"
    }}
  ],
  "dynasty_info": {{
    "name": "Ruling dynasty/empire",
    "period": "Time period",
    "capital": "Capital city",
    "known_for": "What this dynasty is known for"
  }},
  "world_context": "What was happening in the world when this monument was built",
  "legacy": "How this monument shaped Indian history and culture"
}}
Include 6-10 timeline events from construction to present day."""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian historian. Provide accurate historical timelines. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1200,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        raise HTTPException(500, "Could not parse timeline response")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Timeline generation error: {str(e)}")


# ── Monument Search (Groq AI) ─────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str

@app.post("/search-monument")
async def search_monument(req: SearchRequest):
    """Search for Indian heritage monuments by name, location, or description."""
    try:
        client = get_groq_client()
        prompt = f"""You are an expert Indian heritage database. The user is searching for: "{req.query}"

Find the most relevant Indian heritage monuments matching this query.
The query could be a monument name, location, architectural style, dynasty, or description.

Return ONLY valid JSON:
{{
  "query": "{req.query}",
  "results": [
    {{
      "name": "Monument name",
      "location": "City, State",
      "category": "Fort/Temple/Palace/etc.",
      "match_reason": "Why this matches the query",
      "brief_description": "One sentence description",
      "unesco": true or false,
      "built_year": "Year/Period"
    }}
  ],
  "total": 5,
  "suggestion": "Did you mean...? (only if query seems misspelled)"
}}
Return up to 6 most relevant results."""

        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert Indian heritage database. Return accurate search results. Return valid JSON only."},
                {"role": "user",   "content": prompt},
            ],
            temperature=0.2,
            max_tokens=900,
        )
        content = resp.choices[0].message.content.strip()
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            return json.loads(m.group())
        return {"query": req.query, "results": [], "total": 0}
    except Exception as e:
        raise HTTPException(500, f"Search error: {str(e)}")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    print("=" * 70)
    print("  विरासत (Virasat) - Backend API v3.0")
    print("  http://localhost:8000")
    print("  Docs: http://localhost:8000/docs")
    print("=" * 70)
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)

