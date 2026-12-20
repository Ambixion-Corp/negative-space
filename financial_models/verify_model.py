"""Calculate every formula in the workbook and fail if any gives an error. Works without Excel."""
import sys
from pathlib import Path

import formulas
import openpyxl

BOOK = Path(__file__).with_name("NegativeSpace_Master_Financial_and_Operations_Model.xlsx")
KEY_CELLS = [
    ("Tuition target (AED)", "Executive_Summary", "B5"),
    ("Jan 2027 ending cash (AED)", "Cash_Bridge_and_Runway", "D25"),
    ("Full year revenue (AED)", "12_Month_Proforma", "N18"),
    ("Full year EBITDA (AED)", "12_Month_Proforma", "N30"),
    ("Grant total (USD)", "Dubai_Grant_Scenario", "C6"),
    ("Team pool (USD)", "Dubai_Grant_Scenario", "C10"),
    ("Team split total (USD)", "Dubai_Grant_Scenario", "C19"),
    ("Tranche total (USD)", "Dubai_Grant_Scenario", "D27"),
]


def main():
    solution = formulas.ExcelModel().loads(str(BOOK)).finish().calculate()
    values = {}
    for key, cell in solution.items():
        if hasattr(cell, "value") and ":" not in str(key):
            values[str(key).upper()] = cell.value[0, 0]

    def value(sheet, cell):
        return values.get(f"'[{BOOK.name}]{sheet}'!{cell}".upper())

    count, bad = 0, []
    for ws in openpyxl.load_workbook(BOOK):
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    count += 1
                    v = value(ws.title, c.coordinate)
                    if v is None or str(v).startswith("#"):
                        bad.append(f"{ws.title}!{c.coordinate}: {c.value} gives {v}")
    for name, sheet, cell in KEY_CELLS:
        print(f"{name}: {value(sheet, cell)}")
    print(f"{count} formulas calculated, {len(bad)} errors")
    print("\n".join(bad[:20]))
    return 1 if bad or not count else 0


if __name__ == "__main__":
    sys.exit(main())
