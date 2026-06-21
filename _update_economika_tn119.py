# -*- coding: utf-8 -*-
"""Пересчёт экономика1 при Тн = 119."""
from pathlib import Path
from docx import Document

V0 = 5128
Tn = 119
Kn = 0.7
Kt = 0.8
DST = [0.05, 0.10, 0.15, 0.55, 0.15]
To = round(Tn * 1.07, 2)

Tut_stages = [round(d * Kn * Kt * To, 2) for d in DST]
Tut = round(sum(Tut_stages), 2)
Chr = round(Tut / (0.25 * 229), 2)

Zp_osn = round(39.44 * Tut * 1.2, 2)
Zp_dop = round(Zp_osn * 17 / 100, 2)
Osz = round((Zp_osn + Zp_dop) * 35 / 100, 2)
M = 29.40
VRmash = round(1.1 * V0 / 100 * 6, 2)
PrZ = round(Zp_osn * 5 / 100, 2)
NR = round(Zp_osn * 7 / 100, 2)
Sr = round(Zp_osn + Zp_dop + Osz + M + VRmash + PrZ + NR, 2)
Profit = round(Sr * 17 / 100, 2)
NDS = round((Sr + Profit) * 20 / 100, 2)
Co = round(Sr + Profit + NDS, 2)

V0_DETAIL = (
    'Объём функций программного средства Woody сформирован по основным подсистемам: '
    'регистрация и авторизация (245), профиль пользователя (315), публикация постов (425), '
    'лента и взаимодействие с постами (385), друзья и подписки (445), личные сообщения (520), '
    'уведомления (235), поиск мастеров (275), каталог товаров (465), отзывы (260), '
    'модерация и жалобы (380), настройки и карта магазина (355), общие компоненты интерфейса (295). '
    f'Суммарный объём V0 = {V0} условных машино-команд. '
    f'Нормативная трудоёмкость программного продукта составляет Тн = {Tn} человеко-дней.'
)


def fmt(x):
    return f'{round(x, 2):.2f}'.replace('.', ',')


def set_cell(cell, text):
    if cell.paragraphs:
        cell.paragraphs[0].text = text
        for p in cell.paragraphs[1:]:
            p.text = ''
    else:
        cell.text = text


def set_paragraph(paragraph, text):
    if paragraph.runs:
        paragraph.runs[0].text = text
        for r in paragraph.runs[1:]:
            r.text = ''
    else:
        paragraph.text = text


def update_tables(doc):
    for row in doc.tables[0].rows:
        if 'Нормативная трудоемкость' in row.cells[0].text:
            set_cell(row.cells[-1], str(Tn))

    for row in doc.tables[5].rows:
        if 'dст' in row.cells[0].text or 'дст' in row.cells[0].text:
            for i, d in enumerate(DST, start=1):
                set_cell(row.cells[i], fmt(d))

    for row in doc.tables[6].rows:
        if 'Уточненная трудоемкость' in row.cells[0].text:
            for i, val in enumerate(Tut_stages, start=1):
                set_cell(row.cells[i], fmt(val))
            set_cell(row.cells[6], fmt(Tut))

    set_cell(doc.tables[9].rows[2].cells[3], fmt(Tut))

    row = doc.tables[11].rows[2]
    set_cell(row.cells[5], fmt(Tut))
    set_cell(row.cells[7], fmt(Zp_osn))

    t19_map = {
        'ЗП осн': fmt(Zp_osn),
        'ЗП доп': fmt(Zp_dop),
        'Осз': fmt(Osz),
        'ВРмаш': fmt(VRmash),
        'ПрЗ': fmt(PrZ),
        'НР': fmt(NR),
        'Ср': fmt(Sr),
    }
    for row in doc.tables[19].rows:
        key = row.cells[1].text.strip()
        if key in t19_map:
            set_cell(row.cells[-1], t19_map[key])

    t22_map = {
        'Спол': fmt(Sr),
        'Пр': fmt(Profit),
        'НДС': fmt(NDS),
        'Цо': fmt(Co),
    }
    for row in doc.tables[22].rows:
        key = row.cells[1].text.strip()
        if key in t22_map:
            set_cell(row.cells[-1], t22_map[key])


def replace_paragraphs(doc):
    replacements = [
        (f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}', f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}'),
        ('35,35 / (0,25 × 229) = 0,62', f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}'),
        ('50,93 / (0,25 × 229) = 0,89', f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}'),
        ('59  + (59 × 0,07) = 63,13', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        ('85  + (85 × 0,07) = 90,95', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        ('102  + (102 × 0,07) = 109,14', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        ('Тн = 59', f'Тн = {Tn}'),
        ('Тн = 85', f'Тн = {Tn}'),
        ('Тн = 93', f'Тн = {Tn}'),
        ('Тн = 102', f'Тн = {Tn}'),
        ('59 человеко-дня', f'{Tn} человеко-дня'),
        ('85 человеко-дня', f'{Tn} человеко-дня'),
        ('93 человеко-дня', f'{Tn} человеко-дня'),
        ('102 человеко-дня', f'{Tn} человеко-дня'),
        (f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        ('ЗП доп = 1673,04 х 17/100 = 284,42', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        ('ЗП доп = 2410,42 х 17/100 = 409,77', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        (f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}',
         f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}'),
        (f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}', f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}'),
        (f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}',
         f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}'),
        (f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        ('себестоимость 3211,18 руб. и предполагаемую отпускную цену – 4508,50',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        ('себестоимость 4464,36 руб. и предполагаемую отпускную цену – 6267,96',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        ('себестоимость 4789,11 руб. и предполагаемую отпускную цену – 6723,91',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        (f'чистая прибыль составляет {fmt(Profit)}', f'чистая прибыль составляет {fmt(Profit)}'),
        ('чистая прибыль составляет 545,90', f'чистая прибыль составляет {fmt(Profit)}'),
        ('чистая прибыль составляет 758,94', f'чистая прибыль составляет {fmt(Profit)}'),
        (f'НР = 7 / 100  {fmt(Zp_osn)}', f'НР = 7 / 100  {fmt(Zp_osn)}'),
        (f'ПрЗ = 5 / 100  {fmt(Zp_osn)}', f'ПрЗ = 5 / 100  {fmt(Zp_osn)}'),
        (f'{fmt(To)} человеко-дней', f'{fmt(To)} человеко-дней'),
        ('63,13 человеко-дней', f'{fmt(To)} человеко-дней'),
        ('90,95 человеко-дней', f'{fmt(To)} человеко-дней'),
        ('109,14 человеко-дней', f'{fmt(To)} человеко-дней'),
        ('99,51 человеко-дней', f'{fmt(To)} человеко-дней'),
        # числовые замены — с конца длинных строк
        ('6267,96', fmt(Co)),
        ('6723,91', fmt(Co)),
        ('7422,07', fmt(Co)),
        ('8570,57', fmt(Co)),
        ('4508,50', fmt(Co)),
        ('4464,36', fmt(Sr)),
        ('4789,11', fmt(Sr)),
        ('5286,38', fmt(Sr)),
        ('6104,39', fmt(Sr)),
        ('3211,18', fmt(Sr)),
        ('1428,43', fmt(NDS)),
        ('1237,01', fmt(NDS)),
        ('1120,65', fmt(NDS)),
        ('1044,66', fmt(NDS)),
        ('751,42', fmt(NDS)),
        ('1037,75', fmt(Profit)),
        ('898,68', fmt(Profit)),
        ('814,15', fmt(Profit)),
        ('758,94', fmt(Profit)),
        ('545,90', fmt(Profit)),
        ('3375,43', fmt(Zp_osn)),
        ('2892,69', fmt(Zp_osn)),
        ('2637,59', fmt(Zp_osn)),
        ('2410,42', fmt(Zp_osn)),
        ('1673,04', fmt(Zp_osn)),
        ('1382,24', fmt(Osz)),
        ('1184,56', fmt(Osz)),
        ('1080,09', fmt(Osz)),
        ('987,07', fmt(Osz)),
        ('685,11', fmt(Osz)),
        ('573,82', fmt(Zp_dop)),
        ('491,76', fmt(Zp_dop)),
        ('448,39', fmt(Zp_dop)),
        ('409,77', fmt(Zp_dop)),
        ('284,42', fmt(Zp_dop)),
        ('236,28', fmt(NR)),
        ('202,49', fmt(NR)),
        ('184,63', fmt(NR)),
        ('168,77', fmt(PrZ)),
        ('168,73', fmt(NR)),
        ('144,63', fmt(PrZ)),
        ('131,88', fmt(PrZ)),
        ('120,52', fmt(PrZ)),
        ('83,65', fmt(PrZ)),
    ]

    for p in doc.paragraphs:
        if 'Суммарный объём V0' in p.text and 'Woody' in p.text:
            set_paragraph(p, V0_DETAIL)
            continue
        text = p.text
        for old, new in replacements:
            if old != new:
                text = text.replace(old, new)
        if text != p.text:
            set_paragraph(p, text)


def main():
    sources = [
        Path('экономика1_v3.docx'),
        Path('экономика1_v2.docx'),
        Path('экономика1_updated.docx'),
        Path('экономика1.docx'),
    ]
    src = next((p for p in sources if p.exists()), sources[0])
    doc = Document(src)
    update_tables(doc)
    replace_paragraphs(doc)

    for out in [Path('экономика1_v3.docx'), Path('экономика1.docx')]:
        try:
            doc.save(out)
            print(f'Saved: {out}')
            break
        except PermissionError:
            continue
    else:
        out = Path('экономика1_tn119.docx')
        doc.save(out)
        print(f'Saved: {out}')

    print(f'Tn={Tn} To={fmt(To)} Tut={fmt(Tut)} Chr={fmt(Chr)}')
    print(f'Sr={fmt(Sr)} Co={fmt(Co)}')
    print(f'Tut stages: {[fmt(s) for s in Tut_stages]}')


if __name__ == '__main__':
    main()
