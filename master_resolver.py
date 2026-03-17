"""
master_resolver.py

Detects MASTER ITEM from normalized name.
Clubs different ERP names into the same real product.
Example:
'CKN BRST BNLS FRSH' → Chicken Breast
'TOWEL BATH WHITE' → Bath Towel
"""

from collections import defaultdict


# ============================================================
# CORE PRODUCT WORDS (WHAT the item is)
# ============================================================

MEAT_TYPES = {
    "chicken", "mutton", "lamb", "beef", "pork", "fish", "prawn", "shrimp"
}

CHICKEN_CUTS = {
    "breast", "wings", "thigh", "leg", "drumstick", "whole"
}

PROCESSED_MEAT = {
    "salami", "sausage", "ham", "bacon", "pepperoni"
}

DAIRY_PRODUCTS = {
    "milk", "paneer", "cheese", "butter", "curd", "yogurt", "cream"
}

VEGETABLES = {
    "onion", "potato", "tomato", "cabbage", "capsicum", "carrot",
    "spinach", "mushroom", "garlic", "ginger"
}

TOWEL_TYPES = {
    "bath", "hand", "face"
}

LINEN_TYPES = {
    "bedsheet", "sheet", "pillow", "blanket", "napkin"
}


# ============================================================
# MASTER ITEM DETECTOR
# ============================================================

def resolve_master_item(normalized_name: str):
    """
    Converts normalized tokens into a clean MASTER PRODUCT NAME.

    Returns:
    (main_category, subcategory, master_name)
    """

    if not normalized_name:
        return ("Unknown", "Unknown", "Unknown")

    tokens = set(normalized_name.split())


    # ---------------- CHICKEN ----------------
    if "chicken" in tokens:
        for cut in CHICKEN_CUTS:
            if cut in tokens:
                return ("Chicken", cut.capitalize(), f"Chicken {cut.capitalize()}")

        for proc in PROCESSED_MEAT:
            if proc in tokens:
                return ("Chicken", proc.capitalize(), f"Chicken {proc.capitalize()}")

        return ("Chicken", "Whole", "Chicken Whole")


    # ---------------- OTHER MEAT ----------------
    for meat in MEAT_TYPES:
        if meat in tokens:
            for proc in PROCESSED_MEAT:
                if proc in tokens:
                    return (meat.capitalize(), proc.capitalize(), f"{meat.capitalize()} {proc.capitalize()}")
            return (meat.capitalize(), "General", meat.capitalize())


    # ---------------- ICE CREAM (special-case) ----------------
    if "ice" in tokens and "cream" in tokens:
        return ("Dairy", "Ice Cream", "Ice Cream")

    # ---------------- DAIRY ----------------
    for dairy in DAIRY_PRODUCTS:
        if dairy in tokens:
            return ("Dairy", dairy.capitalize(), dairy.capitalize())


    # ---------------- VEGETABLES ----------------
    for veg in VEGETABLES:
        if veg in tokens:
            return ("Vegetables", veg.capitalize(), veg.capitalize())


    # ---------------- TOWELS ----------------
    if "towel" in tokens:
        for t in TOWEL_TYPES:
            if t in tokens:
                return ("Linen", "Towels", f"{t.capitalize()} Towel")
        return ("Linen", "Towels", "Towel")


    # ---------------- OTHER LINEN ----------------
    for item in LINEN_TYPES:
        if item in tokens:
            return ("Linen", item.capitalize(), item.capitalize())


    # ---------------- FALLBACK ----------------
    # Use the canonical normalized tokens (already sorted) to build a stable
    # master name. Take up to two tokens to keep names concise.
    words = normalized_name.split()
    if len(words) >= 2:
        return ("Misc", " ".join([w.capitalize() for w in words[:2]]),
                f"{words[0].capitalize()} {words[1].capitalize()}")
    elif words:
        return ("Misc", words[0].capitalize(), words[0].capitalize())

    return ("Misc", "Unknown", "Unknown")