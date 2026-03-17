"""
processor.py

Reads ERP Excel and builds a structured grouped inventory:

Category → Subcategory → Master Item → Pack Size → ERP Codes
"""

import pandas as pd
from collections import defaultdict

from name_normalizer import normalize_name
from master_resolver import resolve_master_item


# Excel column mapping (fixed format)
COL_CODE  = 0
COL_NAME  = 2
COL_SIZE  = 5
COL_UNIT  = 6
COL_SUNIT = 10


# ---------------- Quantity formatter ----------------
def _format_size(size_val):
    """convert 750.000 → 750"""
    try:
        f = float(size_val)
        if f == int(f):
            return str(int(f))
        return f"{f:.2f}".rstrip("0")
    except:
        return ""


def _build_quantity(size, unit):
    size = _format_size(size)
    if size:
        return f"{size} {unit}"
    return f"0 {unit}"


# ---------------- Main Processor ----------------
def process_file(file_source):

    # read excel
    df = pd.read_excel(file_source, header=None, dtype=str, engine="openpyxl")

    # skip header rows
    data = df.iloc[4:].copy()
    data.columns = list(range(len(data.columns)))

    # remove empty names
    data = data[data[COL_NAME].notna() & (data[COL_NAME].astype(str).str.strip() != "")]
    data = data.reset_index(drop=True)

    # extract columns
    names = data[COL_NAME].astype(str).str.strip()
    codes = data[COL_CODE].astype(str).str.strip()

    sizes = data[COL_SIZE].astype(str).str.strip().replace({"nan": "", "NaN": ""})
    units_po = data[COL_UNIT].astype(str).str.strip().replace({"nan": "", "NaN": ""})
    units_stock = data[COL_SUNIT].astype(str).str.strip().replace({"nan": "", "NaN": ""})

    units = units_po.where(units_po != "", units_stock).where(
        units_po.where(units_po != "", units_stock) != "", "Nos"
    )

    quantities = [_build_quantity(s, u) for s, u in zip(sizes, units)]

    # -------------------------------------------------
    # BUILD HIERARCHY
    # -------------------------------------------------

    # structure:
    # category -> subcategory -> master item -> pack size -> codes

    # hierarchy: category -> subcategory -> master -> pack_size -> list of (code, original_name)
    hierarchy = defaultdict(
        lambda: defaultdict(
            lambda: defaultdict(
                lambda: defaultdict(list)
            )
        )
    )

    for code, raw_name, qty in zip(codes, names, quantities):

        # Step 1: normalize
        normalized = normalize_name(raw_name)

        # Step 2: detect master item
        main_cat, sub_cat, master_name = resolve_master_item(normalized)

        # Step 3: group by pack size — store both code and original name
        hierarchy[main_cat][sub_cat][master_name][qty].append((code, raw_name))

    # -------------------------------------------------
    # CONVERT TO JSON OUTPUT
    # -------------------------------------------------

    output = []

    for main_cat in sorted(hierarchy.keys()):
        subcategories = []

        for sub_cat in sorted(hierarchy[main_cat].keys()):
            masters = []

            for master in sorted(hierarchy[main_cat][sub_cat].keys()):
                variants = []

                # sort pack sizes (largest first)
                def qty_value(q):
                    try:
                        return float(q.split()[0])
                    except:
                        return 0

                sorted_sizes = sorted(
                    hierarchy[main_cat][sub_cat][master].keys(),
                    key=qty_value,
                    reverse=True
                )

                for size in sorted_sizes:
                    entries = hierarchy[main_cat][sub_cat][master][size]
                    # entries is a list of (code, original_name)
                    codes = [e[0] for e in entries if e[0]]
                    original_names = [e[1] for e in entries if e[1]]
                    variants.append({
                        "pack_size": size,
                        "codes": sorted(set(codes)),
                        "original_names": list(dict.fromkeys(original_names))
                    })

                masters.append({
                    "master_name": master,
                    "variants": variants
                })

            subcategories.append({
                "subcategory_name": sub_cat,
                "masters": masters
            })

        output.append({
            "category_name": main_cat,
            "subcategories": subcategories
        })

    return {
        "categories": output
    }