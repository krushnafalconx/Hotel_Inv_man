"""
excel_exporter.py
Creates the downloadable structured inventory Excel.
"""

from io import BytesIO
import pandas as pd


def build_excel(categories):

    output = BytesIO()

    # Excel writer
    writer = pd.ExcelWriter(output, engine="xlsxwriter")
    workbook = writer.book
    sheet = workbook.add_worksheet("Structured Inventory")
    writer.sheets["Structured Inventory"] = sheet

    # ---------- FORMATS ----------
    category_format = workbook.add_format({
        "bold": True,
        "font_size": 16
    })

    subcategory_format = workbook.add_format({
        "bold": True,
        "font_size": 13
    })

    table_header = workbook.add_format({
        "bold": True,
        "border": 1,
        "align": "center"
    })

    cell = workbook.add_format({
        "border": 1
    })

    wrap = workbook.add_format({
        "border": 1,
        "text_wrap": True
    })

    # column widths
    sheet.set_column(0, 0, 15)  # main
    sheet.set_column(1, 1, 15)  # second main
    sheet.set_column(2, 2, 28)  # master
    sheet.set_column(3, 3, 12)  # pack
    sheet.set_column(4, 4, 28)  # codes
    sheet.set_column(5, 5, 60)  # original names

    row = 0

    # ---------- WRITE DATA ----------
    for category in categories:

        # CATEGORY HEADER
        sheet.write(row, 0, category["category_name"], category_format)
        row += 2

        for subcat in category["subcategories"]:

            # SUBCATEGORY
            sheet.write(row, 0, subcat["subcategory_name"], subcategory_format)
            row += 1

            # TABLE HEADER
            sheet.write_row(row, 0,
                            ["Main", "Second main", "Master Item", "Pack Size", "ERP Codes", "Original Item Names"],
                            table_header)
            row += 1

            for master in subcat["masters"]:

                # processor.py produces a `variants` list for each master,
                # where each variant contains `pack_size` and `codes`.
                for variant in master.get("variants", []):
                    codes = variant.get("codes", [])
                    names = variant.get("original_names", [])
                    
                    # Write each code-name pair on separate rows
                    # Add comma after if there are multiple items (clubbed)
                    for idx, (code, name) in enumerate(zip(codes, names)):
                        is_last = (idx == len(codes) - 1)
                        
                        code_display = code if is_last else f"{code},"
                        name_display = name if is_last else f"{name},"
                        
                        sheet.write(row, 0, category["category_name"], cell)
                        sheet.write(row, 1, subcat["subcategory_name"], cell)
                        sheet.write(row, 2, master.get("master_name", ""), cell)
                        sheet.write(row, 3, variant.get("pack_size", ""), cell)
                        sheet.write(row, 4, code_display, wrap)
                        sheet.write(row, 5, name_display, wrap)
                        row += 1

            row += 2

        row += 2

    writer.close()
    output.seek(0)

    return output