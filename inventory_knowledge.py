# inventory_knowledge.py
"""
Inventory knowledge engine.

Handles:
- learned vocabulary classification
- subcategory detection
- duplicate clubbing (name normalization)
"""

import json
import os
import re
from collections import defaultdict, Counter

KNOWLEDGE_FILE = "knowledge.json"

# memory containers
WORD_CATEGORY_MAP = {}
CATEGORY_WORD_STATS = defaultdict(Counter)
FRUIT_TYPE_MAP = {}


# ================= NORMALIZATION =================

STOPWORDS = {
    "fresh","frozen","local","imported","big","small","large","medium",
    "pkt","packet","pack","tin","box","bag","bottle","jar","can",
    "nos","no","pcs","pc","piece","pieces","code","number",
    "gm","gms","gram","grams","kg","kgs","kilogram","ltr","liter","litre","ml"
}

def normalize_name(name: str) -> str:
    """Create master name for clubbing duplicates"""

    if not isinstance(name, str):
        return "Unknown"

    text = name.lower()

    # remove numbers + units
    text = re.sub(r"\d+(\.\d+)?\s?(kg|g|gm|grams|ml|ltr|liter|litre|nos|pcs|pc)?", "", text)

    # remove punctuation
    text = re.sub(r"[^a-z\s]", " ", text)

    words = [w for w in text.split() if w not in STOPWORDS]

    # preserve original order but remove duplicates while keeping first occurrence
    seen = set()
    deduped = []
    for w in words:
        if w in seen:
            continue
        seen.add(w)
        deduped.append(w)
    words = deduped

    if not words:
        return name.strip()

    return " ".join(words).title()


# ================= KNOWLEDGE LOADING =================

def load_knowledge():
    """Load knowledge.json if exists"""

    global WORD_CATEGORY_MAP
    global FRUIT_TYPE_MAP

    if not os.path.exists(KNOWLEDGE_FILE):
        raise FileNotFoundError("knowledge.json not found")

    with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    WORD_CATEGORY_MAP = data.get("word_to_category", {})
    FRUIT_TYPE_MAP = data.get("fruit_types", {})


# ================= CATEGORY PREDICTION =================

def tokenize(text: str):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    return [w for w in text.split() if len(w) > 2]


def predict_category_from_knowledge(name: str):
    """Predict category using learned vocabulary"""

    if not WORD_CATEGORY_MAP:
        return None

    words = tokenize(name)

    scores = defaultdict(int)

    for w in words:
        if w in WORD_CATEGORY_MAP:
            scores[WORD_CATEGORY_MAP[w]] += 3  # strong weight

    if not scores:
        return None

    # choose highest score
    return max(scores, key=scores.get)


# ================= SUBCATEGORY DETECTION =================

MEAT_CUTS = {
    "breast","wings","wing","drumstick","leg","liver","keema","kheema",
    "boneless","mince","salami","sausage","fillet","steak","slice"
}

def detect_subcategory(name: str, category: str) -> str:
    """Automatic subcategory detection"""

    name_l = name.lower()

    # chicken/mutton/fish -> cut type
    if category in ("Chicken","Mutton & Lamb","Fish & Seafood","Prawn & Shrimp"):
        for cut in MEAT_CUTS:
            if cut in name_l:
                return cut.title()
        return "Other Cuts"

    # fruits -> fruit name
    if category == "Fruits":
        fruits = [
            "apple","banana","mango","orange","papaya","pineapple",
            "watermelon","muskmelon","kiwi","pear","plum","peach",
            "grapes","pomegranate","guava","litchi","sapota","cherry"
        ]
        # match longer fruit names first to avoid 'apple' matching inside 'pineapple'
        for f in sorted(fruits, key=lambda x: -len(x)):
            if re.search(r"\b" + re.escape(f) + r"\b", name_l):
                # attempt to find a more specific type/code from knowledge
                type_info = find_fruit_type(name_l)
                if type_info:
                    tname, codes = type_info
                    display = f"{f.title()} - {tname.title()}"
                    if codes:
                        display += f" (Codes: {', '.join(codes)})"
                    return display
                return f.title()
        return "Other Fruits"

    # vegetables -> vegetable name
    if category == "Vegetables":
        vegs = [
            "onion","potato","tomato","carrot","capsicum","broccoli",
            "cabbage","cauliflower","spinach","mushroom","garlic",
            "ginger","chilli","beans","peas","brinjal"
        ]
        for v in vegs:
            if v in name_l:
                return v.title()
        return "Other Vegetables"

    # dairy
    if category == "Dairy":
        dairy = ["milk","butter","cheese","paneer","cream","curd","yogurt","ghee"]
        for d in dairy:
            if d in name_l:
                return d.title()
        return "Other Dairy"

    return "General"


def find_fruit_type(name_l: str):
    """Try to match a fruit type from loaded knowledge.

    Returns (type_key, [codes]) or None
    """
    if not FRUIT_TYPE_MAP:
        return None

    # simple approach: check for known keys as substrings
    for key, codes in FRUIT_TYPE_MAP.items():
        if key in name_l:
            return (key, codes)

    # fallback: match by first two tokens
    tokens = tokenize(name_l)
    if tokens:
        candidate = " ".join(tokens[:2])
        if candidate in FRUIT_TYPE_MAP:
            return (candidate, FRUIT_TYPE_MAP[candidate])

    return None