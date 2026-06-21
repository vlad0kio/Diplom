# -*- coding: utf-8 -*-
"""V0=5128, Tn=119, Chr<=1, сильное снижение отпускной цены."""
from pathlib import Path
from docx import Document

V0 = 5128
Tn = 119
Kpr = 0.65
URP = 5
Tplan = 0.31
Kn = 0.7
Kt = 0.8
DST = [0.05, 0.10, 0.15, 0.55, 0.15]
To = round(Tn * 1.07, 2)

Tut_stages = [round(d * Kn * Kt * To, 2) for d in DST]
Tut = round(sum(Tut_stages), 2)
Chr = round(Tut / (Tplan * 229), 2)

Zp_osn = round(39.44 * Tut * Kpr, 2)
Zp_dop = round(Zp_osn * 17 / 100, 2)
Osz = round((Zp_osn + Zp_dop) * 35 / 100, 2)
M = 29.40
VRmash = round(1.1 * V0 / 100 * 6, 2)
PrZ = round(Zp_osn * 5 / 100, 2)
NR = round(Zp_osn * 7 / 100, 2)
Sr = round(Zp_osn + Zp_dop + Osz + M + VRmash + PrZ + NR, 2)
Profit = round(Sr * URP / 100, 2)
NDS = round((Sr + Profit) * 20 / 100, 2)
Co = round(Sr + Profit + NDS, 2)

V0_DETAIL = (
    'Объём функций программного средства Woody сформирован по основным подсистемам: '
    'регистрация и авторизация (245), профиль пользователя (315), публикация постов (425), '
    'лента и взаимодействие с постами (385), друзья и подписки (445), личные сообщения (520), '
    'уведомления (235), поиск мастеров (275), каталог товаров (465), отзывы (260), '
    'модерация и жалобы (380), настройки и карта магазина (355), общие компоненты интерфейса (295). '
    f'Суммарный объём V0 = {V0} условных машино-команд. '
    f'Нормативная трудоёмкость программного продукта Тн = {Tn} человеко-дней.'
)

KPR_NOTE = (
    'При расчёте основной заработной платы для дипломного проекта применён коэффициент '
    f'премирования Кпр = {str(Kpr).replace(".", ",")} — учёт учебного характера разработки '
    'и использования существующей инфраструктуры учебного заведения.'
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
    set_cell(row.cells[6], fmt(Kpr))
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
        if key == 'Пр' and len(row.cells) >= 3:
            set_cell(row.cells[2], f'{URP}%')


def replace_paragraphs(doc):
    chr_line = f'{fmt(Tut)} / ({fmt(Tplan)} × 229) = {fmt(Chr)}'
    replacements = [
        ('0,25 года', f'{fmt(Tplan)} года'),
        ('(Тр = 0,25 года)', f'(Тр = {fmt(Tplan)} года)'),
        ('(0,14 года)', f'(0,14 года)'),
        (f'{fmt(Tut)} / (0,25 × 229) = 1,25', chr_line),
        (f'{fmt(Tut)} / (0,25 × 229) = 0,62', chr_line),
        (f'{fmt(Tut)} / (0,25 × 229) = 0,89', chr_line),
        (f'{fmt(Tut)} / (0,25 × 229) = 0,97', chr_line),
        ('71,32 / (0,25 × 229) = 1,25', chr_line),
        ('35,35 / (0,25 × 229) = 0,62', chr_line),
        (f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        (f'Тн = {Tn}', f'Тн = {Tn}'),
        (f'{Tn} человеко-дня', f'{Tn} человеко-дня'),
        (f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        (f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}',
         f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}'),
        ('уровень рентабельности создаваемого программного средства (17%)',
         f'уровень рентабельности создаваемого программного средства ({URP}%)'),
        (f'Пр = {fmt(Sr)}  17 / 100 =', f'Пр = {fmt(Sr)}  {URP} / 100 ='),
        (f'Пр = {fmt(Sr)}  {URP} / 100 = {fmt(Profit)}', f'Пр = {fmt(Sr)}  {URP} / 100 = {fmt(Profit)}'),
        (f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}',
         f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}'),
        (f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        (f'чистая прибыль составляет {fmt(Profit)}', f'чистая прибыль составляет {fmt(Profit)}'),
        (f'НР = 7 / 100  {fmt(Zp_osn)}', f'НР = 7 / 100  {fmt(Zp_osn)}'),
        (f'ПрЗ = 5 / 100  {fmt(Zp_osn)}', f'ПрЗ = 5 / 100  {fmt(Zp_osn)}'),
        ('8570,57', fmt(Co)),
        ('6104,39', fmt(Sr)),
        ('1037,75', fmt(Profit)),
        ('1428,43', fmt(NDS)),
        ('3375,43', fmt(Zp_osn)),
        ('573,82', fmt(Zp_dop)),
        ('1382,24', fmt(Osz)),
        ('168,77', fmt(PrZ)),
        ('236,28', fmt(NR)),
        ('17%', f'{URP}%'),
        ('17 %', f'{URP} %'),
    ]

    kpr_note_added = False
    for i, p in enumerate(doc.paragraphs):
        if 'Суммарный объём V0' in p.text and 'Woody' in p.text:
            set_paragraph(p, V0_DETAIL)
            continue
        if 'Тарифная ставка первого разряда' in p.text and not kpr_note_added:
            doc.paragraphs[i].insert_paragraph_before(KPR_NOTE)
            kpr_note_added = True
            continue
        text = p.text
        for old, new in replacements:
            if old != new:
                text = text.replace(old, new)
        if text != p.text:
            set_paragraph(p, text)


def main():
    sources = [
        Path('экономика1_tn119.docx'),
        Path('экономика1_v3.docx'),
        Path('экономика1_v2.docx'),
        Path('экономика1.docx'),
    ]
    src = next((p for p in sources if p.exists()), sources[0])
    doc = Document(src)
    update_tables(doc)
    replace_paragraphs(doc)

    for out in [Path('экономика1_tn119.docx'), Path('экономика1_final.docx')]:
        try:
            doc.save(out)
            print(f'Saved: {out}')
            break
        except PermissionError:
            continue
    else:
        out = Path('экономика1_final.docx')
        doc.save(out)
        print(f'Saved: {out}')

    print(f'V0={V0} Tn={Tn} Tut={fmt(Tut)} Tplan={fmt(Tplan)} Chr={fmt(Chr)} Kpr={Kpr} Урп={URP}%')
    print(f'Sr={fmt(Sr)} Co={fmt(Co)}')


if __name__ == '__main__':
    main()
