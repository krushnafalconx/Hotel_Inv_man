"""
name_normalizer.py

Strong ERP name normalizer.
Converts store shorthand → real product language.
This prepares data for master item detection.
"""

import re


# ============================================================
# 1. ABBREVIATION EXPANSION DICTIONARY (VERY LARGE)
# ============================================================

ABBREVIATIONS = {

    # --- meats ---
    "CKN": "chicken",
    "CHK": "chicken",
    "CHKN": "chicken",
    "CHIC": "chicken",
    "BRST": "breast",
    "BNLS": "boneless",
    "WNG": "wings",
    "WNGS": "wings",
    "THGH": "thigh",
    "THG": "thigh",
    "LEG": "leg",
    "DRMSTK": "drumstick",
    "DRUMSTK": "drumstick",
    "DRUM": "drumstick",
    "MTN": "mutton",
    "MUT": "mutton",
    "BF": "beef",
    "PORK": "pork",
    "SALMI": "salami",
    "SLMI": "salami",

    # --- fish ---
    "BS": "basa",
    "BASA": "basa",
    "SUR": "surmai",
    "PRWN": "prawn",
    "PRWNS": "prawn",
    "SHRMP": "shrimp",

    # --- dairy ---
    "MLK": "milk",
    "PNR": "paneer",
    "CHS": "cheese",
    "CHZ": "cheese",
    "BTTR": "butter",
    "CRD": "curd",
    "YGT": "yogurt",
    "CRM": "cream",

    # --- vegetables ---
    "ONN": "onion",
    "ONI": "onion",
    "POT": "potato",
    "POTTO": "potato",
    "TMT": "tomato",
    "TOM": "tomato",
    "CAB": "cabbage",
    "CAULI": "cauliflower",
    "CAPS": "capsicum",
    "CHRRY": "cherry",
    "MUSH": "mushroom",
    "CORI": "coriander",
    "GING": "ginger",
    "GAR": "garlic",

    # --- grocery ---
    "RCE": "rice",
    "BASM": "basmati",
    "ATT": "atta",
    "MD": "maida",
    "SUJI": "semolina",
    "DAL": "dal",
    "CHNA": "chana",
    "KBL": "kabuli",

    # --- housekeeping ---
    "TWL": "towel",
    "TOW": "towel",
    "BT": "bath",
    "HD": "hand",
    "FT": "face",
    "BLKT": "blanket",
    "PIL": "pillow",
    "PILW": "pillow",
    "BEDSHT": "bedsheet",
    "SHT": "sheet",
    "NAP": "napkin",
    "TIS": "tissue",
    "TISS": "tissue",

    # --- engineering ---
    "BLB": "bulb",
    "LT": "light",
    "SW": "switch",
    "SCKT": "socket",
    "WR": "wire",
    "CBL": "cable",
    "PMP": "pump",
    "MTR": "motor",

    # --- packaging / units ---
    "LTR": "liter",
    "LT": "liter",
    "ML": "ml",
    "KG": "kg",
    "KGS": "kg",
    "GM": "g",
    "GMS": "g",
    "GRM": "g",
    "PKT": "packet",
    "PK": "packet",
    "BTL": "bottle",
    "BTLS": "bottle",
    "BOX": "box",
    "TIN": "tin",

    # --- conditions ---
    "FRSH": "fresh",
    "FRESH": "fresh",
    "FRZ": "frozen",
    "FZ": "frozen",
    "CLN": "clean",
    "LCL": "local",
    "IMP": "imported",
}


# ============================================================
# 2. WORDS THAT DO NOT DEFINE PRODUCT IDENTITY
# (VERY IMPORTANT — prevents false splitting)
# ============================================================

REMOVE_WORDS = {
    "fresh", "frozen", "clean", "local", "imported", "white",
    "large", "small", "medium", "premium", "brand", "new",
    "old", "half", "full", "pcs", "pc", "piece", "pieces",
    "best", "quality", "grade", "no1", "no2", "special",
    "super", "fine", "select", "choice", "daily", "hotel",
    "use", "kitchen", "store", "supply", "supplies"
}


# ============================================================
# 3. STOPWORDS (structure noise)
# ============================================================

STOPWORDS = {
    "and", "with", "for", "of", "the", "in", "on"
}


# ============================================================
# 4. MAIN NORMALIZER FUNCTION
# ============================================================

def normalize_name(name: str) -> str:
    """
    Converts ERP shorthand into normalized descriptive tokens.

    Example:
    'CKN BRST BNLS FRSH 2KG' → 'chicken breast boneless'
    """

    if not isinstance(name, str):
        return ""

    name = name.upper()

    # remove punctuation
    name = re.sub(r'[^A-Z0-9 ]', ' ', name)

    tokens = name.split()
    cleaned_tokens = []

    for token in tokens:

        # expand abbreviations
        if token in ABBREVIATIONS:
            token = ABBREVIATIONS[token]

        token = token.lower()

        # remove numeric tokens (sizes handled separately)
        if re.match(r'^\d+', token):
            continue

        # remove stopwords
        if token in STOPWORDS:
            continue

        # remove descriptive noise
        if token in REMOVE_WORDS:
            continue

        cleaned_tokens.append(token)

    # remove duplicates but preserve order
    seen = set()
    final_tokens = []
    for t in cleaned_tokens:
        if t not in seen:
            final_tokens.append(t)
            seen.add(t)

    # Canonicalize token order so that 'bag school' and 'school bag'
    # produce the same normalized string — sort alphabetically.
    final_tokens = sorted(final_tokens)

    return " ".join(final_tokens)