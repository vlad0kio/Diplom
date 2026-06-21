# -*- coding: utf-8 -*-
import re
from pathlib import Path
from docx import Document

src = Path(r"d:\Reps\Diplom\Диплом\ПЗ_ДП.docx")
doc = Document(src)
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t:
        print(f"P{i}: {t[:120]}")

print("\n=== TABLES ===")
for ti, table in enumerate(doc.tables):
    rows = []
    for row in table.rows:
        rows.append([c.text.strip().replace("\n", " ") for c in row.cells])
    print(f"\n--- Table {ti+1} ({len(rows)} rows x {len(table.columns)} cols) ---")
    for ri, r in enumerate(rows[:25]):
        print(f"  {ri}: {r}")
    if len(rows) > 25:
        print(f"  ... +{len(rows)-25} more")
