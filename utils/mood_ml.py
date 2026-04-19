"""
utils/mood_ml.py

THIS IS YOUR FIRST REAL ML MODEL.

WHAT YOU'RE LEARNING:
- What a Transformer model is (the architecture behind ChatGPT)
- What "inference" means — running a trained model on new data
- How HuggingFace pipeline works (download → load → predict)
- Why we use a pre-trained model instead of training from scratch
- What sentiment analysis is as an NLP task
- The difference between AI (Groq LLM) and ML (local model)

THE MODEL WE'RE USING:
distilbert-base-uncased-finetuned-sst-2-english
- DistilBERT = a smaller, faster version of BERT
- BERT = Bidirectional Encoder Representations from Transformers
- fine-tuned on SST-2 = Stanford Sentiment Treebank dataset
- It was trained on 67,000+ movie reviews to detect sentiment
- We use it here to detect emotional tone from user's text
- Model size: ~250MB, downloads once, runs locally forever

WHY THIS IS REAL ML:
- Someone collected data (67k movie reviews)
- Labeled it (positive/negative)
- Trained a neural network (BERT architecture)
- We run that trained network on new text (inference)
- The network outputs a probability score
- We map that to cooking mood — our own ML logic on top
"""

import re
from typing import Optional

# ─────────────────────────────────────────────
# LAZY LOADING PATTERN
# We don't load the ML model when the app starts.
# We load it only when first needed.
# Why? Model loading takes 3-5 seconds.
# We don't want the app to feel slow on launch.
# This is called "lazy initialization" — a real
# software engineering pattern.
# ─────────────────────────────────────────────
_sentiment_pipeline = None


def _load_model():
    """
    Load the HuggingFace sentiment model.
    Called once, then cached in _sentiment_pipeline.
    The 'global' keyword lets us modify the module-level variable.
    """
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        try:
            # pipeline() is HuggingFace's easy inference API.
            # It handles: tokenization → model forward pass → output decoding
            # All in one line.
            from transformers import pipeline
            _sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                # device=-1 means CPU (no GPU needed)
                # device=0 would use GPU if available
            )
        except Exception as e:
            print(f"Model load failed: {e}")
            _sentiment_pipeline = None
    return _sentiment_pipeline


# ─────────────────────────────────────────────
# KEYWORD DICTIONARIES
# Rule-based ML — we look for specific words
# to detect Indian cooking context and emotion.
# This layer runs BEFORE the neural network
# and AFTER it to refine results.
# ─────────────────────────────────────────────
TIRED_KEYWORDS = [
    "thak", "tired", "exhausted", "bore", "bored", "sleepy",
    "neend", "thaka", "bahut kaam", "busy day", "long day",
    "no energy", "energy nahi", "kuch nahi karna"
]

HAPPY_KEYWORDS = [
    "khush", "happy", "great", "amazing", "excited", "mast",
    "zabardast", "awesome", "good mood", "accha lag raha",
    "celebrate", "party", "birthday", "anniversary"
]

COMFORT_KEYWORDS = [
    "ghar", "maa", "mom", "homesick", "yaad", "miss",
    "sad", "dukhi", "akela", "lonely", "bura lag raha",
    "comfort", "warm", "cozy"
]

HEALTHY_KEYWORDS = [
    "healthy", "diet", "fit", "gym", "workout", "weight",
    "light", "salad", "protein", "calories", "nutritious",
    "clean eating", "kam tel", "low oil"
]

SPICY_KEYWORDS = [
    "spicy", "teekha", "masala", "mirchi", "hot", "fiery",
    "tadka", "chatpata", "bold"
]


def detect_mood_from_text(user_text: str) -> dict:
    """
    Detects user's cooking mood from free-form text input.

    PIPELINE:
    1. Keyword matching (fast, rule-based)
    2. Sentiment analysis via DistilBERT (ML model)
    3. Combine both signals → final mood

    Args:
        user_text: Whatever the user typed naturally

    Returns:
        dict with:
            - mood: one of our 6 mood categories
            - confidence: 0.0 to 1.0
            - method: "keyword" or "ml_model" or "combined"
            - explanation: what we detected and why
    """
    if not user_text or len(user_text.strip()) < 3:
        return {
            "mood": "relaxed",
            "confidence": 0.3,
            "method": "default",
            "explanation": "Kuch nahi bataya toh relaxed mood assume kiya"
        }

    text_lower = user_text.lower()

    # ── STEP 1: Keyword detection (fast, no ML needed)
    keyword_mood = _keyword_detect(text_lower)

    # ── STEP 2: ML sentiment (neural network inference)
    ml_result = _ml_sentiment(user_text)

    # ── STEP 3: Combine signals
    # If keyword found a strong signal → trust it
    # If no keyword → use ML sentiment to guess
    if keyword_mood["found"]:
        final_mood = keyword_mood["mood"]
        confidence = 0.85
        method = "keyword"
        explanation = f"'{keyword_mood['matched_word']}' se samajh aaya"
    elif ml_result["available"]:
        # Map generic sentiment to cooking mood
        if ml_result["label"] == "NEGATIVE" and ml_result["score"] > 0.75:
            final_mood = "comfort"
            confidence = ml_result["score"] * 0.7
            explanation = "Thoda down lag raha hai — comfort food suggest karenge"
        elif ml_result["label"] == "POSITIVE" and ml_result["score"] > 0.8:
            final_mood = "celebrating"
            confidence = ml_result["score"] * 0.6
            explanation = "Acha mood hai — kuch khaas banate hain"
        else:
            final_mood = "relaxed"
            confidence = 0.5
            explanation = "Neutral vibe — kuch naya try karte hain"
        method = "ml_model"
    else:
        final_mood = "relaxed"
        confidence = 0.4
        method = "fallback"
        explanation = "Default — kuch interesting banate hain"

    return {
        "mood": final_mood,
        "confidence": round(confidence, 2),
        "method": method,
        "explanation": explanation,
        "ml_raw": ml_result,
    }


def _keyword_detect(text: str) -> dict:
    """Rule-based keyword matching."""
    keyword_map = {
        "tired":      TIRED_KEYWORDS,
        "celebrating": HAPPY_KEYWORDS,
        "comfort":    COMFORT_KEYWORDS,
        "healthy":    HEALTHY_KEYWORDS,
        "spicy":      SPICY_KEYWORDS,
    }

    for mood, keywords in keyword_map.items():
        for kw in keywords:
            if kw in text:
                return {"found": True, "mood": mood, "matched_word": kw}

    return {"found": False, "mood": "relaxed", "matched_word": None}


def _ml_sentiment(text: str) -> dict:
    """Run DistilBERT sentiment analysis."""
    model = _load_model()
    if model is None:
        return {"available": False, "label": "POSITIVE", "score": 0.5}

    try:
        # This is the actual neural network inference
        # Input: text string
        # Output: [{"label": "POSITIVE/NEGATIVE", "score": 0.95}]
        result = model(text[:512])[0]  # truncate to 512 tokens (BERT limit)
        return {
            "available": True,
            "label": result["label"],
            "score": result["score"]
        }
    except Exception:
        return {"available": False, "label": "POSITIVE", "score": 0.5}


# ─────────────────────────────────────────────
# MOOD EXPLAINER
# Shows the user what Sous detected about their mood.
# Transparency in AI = trust. Users should know
# why the app is suggesting what it's suggesting.
# This is called "explainable AI" — a real ML principle.
# ─────────────────────────────────────────────
def get_mood_explanation(mood_result: dict) -> str:
    method = mood_result.get("method", "default")
    explanation = mood_result.get("explanation", "")
    confidence = mood_result.get("confidence", 0.5)

    if confidence > 0.8:
        certainty = "confidently"
    elif confidence > 0.6:
        certainty = "likely"
    else:
        certainty = "possibly"

    method_text = {
        "keyword":   "aapke words se",
        "ml_model":  "AI model se",
        "combined":  "keywords + AI dono se",
        "fallback":  "default se",
        "default":   "assumption se",
    }.get(method, "")

    return f"Sous ne {method_text} {certainty} samjha: {explanation}"


# ─────────────────────────────────────────────
# SMART INGREDIENT PARSER
# Parses natural language ingredient input.
# "I have aloo, pyaaz and some tamatar, also jeera"
# → ["aloo", "pyaaz", "tamatar", "jeera"]
# This is NLP text processing — cleaning messy input.
# ─────────────────────────────────────────────
def parse_ingredients_from_text(raw_text: str) -> list:
    """
    Cleans and parses ingredient text into a list.
    Handles: commas, 'and', 'also', extra spaces,
    quantity words (some, a little, thoda, etc.)
    """
    # Remove quantity words that aren't ingredient names
    filler_words = [
        "some", "a little", "thoda", "thodi", "half", "few",
        "couple", "lots of", "plenty of", "and", "also",
        "i have", "main", "aur", "bhi", "hai", "hain",
        "the", "a", "an", "of", "with"
    ]

    # Split by comma or 'and'
    parts = re.split(r'[,।\n]|(\band\b)|(\baur\b)', raw_text)

    cleaned = []
    for part in parts:
        if part is None:
            continue
        part = part.strip().lower()

        # Remove filler words
        for filler in filler_words:
            part = re.sub(rf'\b{filler}\b', '', part)

        # Remove numbers and units
        part = re.sub(r'\d+\s*(g|kg|ml|l|tsp|tbsp|cup|gm|gram|litre)?', '', part)

        part = part.strip()
        if len(part) > 1:  # ignore single characters
            cleaned.append(part)

    return cleaned
