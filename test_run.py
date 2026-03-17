import io, sys
from processor import process_file
from excel_exporter import build_excel

p = r"C:\Users\NAMNEET\Downloads\Sky Jana Item Master 160226.xlsx"
try:
    with open(p,'rb') as f:
        out = process_file(io.BytesIO(f.read()))
    ef = build_excel(out['categories'])
    outp = r"C:\Users\NAMNEET\Downloads\Structured_Inventory_test.xlsx"
    with open(outp,'wb') as o:
        o.write(ef.read())
    print("WROTE", outp)
except Exception as e:
    import traceback
    traceback.print_exc()
    print("ERROR", e)
    sys.exit(1)
