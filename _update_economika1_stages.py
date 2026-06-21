# -*- coding: utf-8 -*-
"""Перераспределение dст: рабочий проект — большинство времени."""
from pathlib import Path
from docx import Document

V0 = 5128
Tn = 85
To = round(Tn * 1.07, 2)
Kn = 0.7
Kt = 0.8
base = Kn * Kt * To

# Рабочий проект — 55% (большинство), остальные стадии сокращены
DST = [0.05, 0.10, 0.15, 0.55, 0.15]
Tut_stages = [round(d * base, 2) for d in DST]
diff = round(sum(Tut_stages), 2) - round(sum(Tut_stages[:-1]), 2) - Tut_stages[-1]
if abs(sum(Tut_stages) - round(base, 2)) > 0.01:
    Tut_stages[3] = round(Tut_stages[3] + round(base, 2) - sum(Tut_stages), 2)
Tut = round(sum(Tut_stages), 2)

def fmt(x):
    return f'{round(x, 2):.2f}'.replace('.', ',')

NEW_TUT = [fmt(s) for s in Tut_stages]


def set_cell_text(cell, text):
    if cell.paragraphs:
        cell.paragraphs[0].text = text
        for p in cell.paragraphs[1:]:
            p.text = ''
    else:
        cell.text = text


def update_table_72(doc):
    # TABLE 5 — коэффициенты dст
    t5 = doc.tables[5]
    for row in t5.rows:
        if 'дст' in row.cells[0].text.lower() or 'dст' in row.cells[0].text:
            for i, val in enumerate(DST, start=1):
                if i < len(row.cells):
                    set_cell_text(row.cells[i], fmt(val))

    # TABLE 6 — Тут по стадиям
    t6 = doc.tables[6]
    for row in t6.rows:
        if 'Уточненная трудоемкость' in row.cells[0].text:
            for i, val in enumerate(Tut_stages, start=1):
                if i < len(row.cells):
                    set_cell_text(row.cells[i], fmt(val))
            if len(row.cells) > 6:
                set_cell_text(row.cells[6], fmt(Tut))


def main():
    path = Path('экономика1_updated.docx')
    if not path.exists():
        path = Path('экономика1.docx')
    doc = Document(path)
    update_table_72(doc)
    out_candidates = [path, Path('экономика1_updated.docx'), Path('экономика1_v2.docx')]
    saved = None
    for out in out_candidates:
        try:
            doc.save(out)
            saved = str(out)
            break
        except PermissionError:
            continue
    if not saved:
        raise PermissionError('Закройте файл в Word и повторите')
    print(f'Saved: {saved}')
    print(f'dст: {DST}')
    print(f'Tut stages: {NEW_TUT} total={fmt(Tut)}')
    print('(Сумма затрат не меняется: сумма dст = 1,0)')


if __name__ == '__main__':
    main()
