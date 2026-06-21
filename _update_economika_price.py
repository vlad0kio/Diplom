# -*- coding: utf-8 -*-
"""Снижение отпускной цены до ~4500 руб. (экономика1_v2.docx)."""
from pathlib import Path
from docx import Document

V0 = 5128
Tn = 59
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
    f'Нормативная трудоёмкость снижена (Тн = {Tn} чел.-дн.) за счёт фреймворка Django, '
    'готовых компонентов аутентификации, типовых шаблонов и повторного использования модулей.'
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
    # 7.1
    t0 = doc.tables[0]
    for row in t0.rows:
        if 'Нормативная трудоемкость' in row.cells[0].text:
            set_cell(row.cells[-1], str(Tn))

    # 7.2 dст
    for row in doc.tables[5].rows:
        if 'dст' in row.cells[0].text or 'дст' in row.cells[0].text:
            for i, d in enumerate(DST, start=1):
                set_cell(row.cells[i], fmt(d))

    # 7.2 Тут
    for row in doc.tables[6].rows:
        if 'Уточненная трудоемкость' in row.cells[0].text:
            for i, val in enumerate(Tut_stages, start=1):
                set_cell(row.cells[i], fmt(val))
            set_cell(row.cells[6], fmt(Tut))

    # 7.3
    set_cell(doc.tables[9].rows[2].cells[3], fmt(Tut))

    # 7.4
    row = doc.tables[11].rows[2]
    set_cell(row.cells[5], fmt(Tut))
    set_cell(row.cells[7], fmt(Zp_osn))

    # 7.6
    t19 = doc.tables[19]
    values = {
        'ЗП осн': fmt(Zp_osn),
        'ЗП доп': fmt(Zp_dop),
        'Осз': fmt(Osz),
        'ВРмаш': fmt(VRmash),
        'ПрЗ': fmt(PrZ),
        'НР': fmt(NR),
        'Ср': fmt(Sr),
    }
    for row in t19.rows:
        key = row.cells[1].text.strip()
        if key in values:
            set_cell(row.cells[-1], values[key])

    # 7.7
    t22 = doc.tables[22]
    price_vals = {
        'Спол': fmt(Sr),
        'Пр': fmt(Profit),
        'НДС': fmt(NDS),
        'Цо': fmt(Co),
    }
    for row in t22.rows:
        key = row.cells[1].text.strip()
        if key in price_vals:
            set_cell(row.cells[-1], price_vals[key])


def replace_paragraphs(doc):
    replacements = [
        ('6267,96', fmt(Co)),
        ('4508,50', fmt(Co)),
        ('4464,36', fmt(Sr)),
        ('3211,18', fmt(Sr)),
        ('758,94', fmt(Profit)),
        ('545,90', fmt(Profit)),
        ('1044,66', fmt(NDS)),
        ('751,42', fmt(NDS)),
        ('2410,42', fmt(Zp_osn)),
        ('1673,04', fmt(Zp_osn)),
        ('409,77', fmt(Zp_dop)),
        ('284,42', fmt(Zp_dop)),
        ('987,07', fmt(Osz)),
        ('685,11', fmt(Osz)),
        ('120,52', fmt(PrZ)),
        ('83,65', fmt(PrZ)),
        ('168,73', fmt(NR)),
        ('117,11', fmt(NR)),
        ('50,93 / (0,25 × 229) = 0,89', f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}'),
        ('35,35 / (0,25 × 229) = 0,62', f'{fmt(Tut)} / (0,25 × 229) = {fmt(Chr)}'),
        ('85  + (85 × 0,07) = 90,95', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        ('59  + (59 × 0,07) = 63,13', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
        ('Тн = 85', f'Тн = {Tn}'),
        ('85 человеко-дня', f'{Tn} человеко-дня'),
        (f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        ('ЗП доп = 2410,42 х 17/100 = 409,77', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        ('ЗП доп = 1673,04 х 17/100 = 284,42', f'ЗП доп = {fmt(Zp_osn)} х 17/100 = {fmt(Zp_dop)}'),
        (f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}',
         f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}'),
        ('Осз = (2410,42 + 409,77) 35%/100 = 987,07',
         f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}'),
        ('Осз = (1673,04 + 284,42) 35%/100 = 685,11',
         f'Осз = ({fmt(Zp_osn)} + {fmt(Zp_dop)}) 35%/100 = {fmt(Osz)}'),
        (f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}', f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}'),
        ('Пр = 4464,36  17 / 100 = 758,94', f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}'),
        ('Пр = 3211,18  17 / 100 = 545,90', f'Пр = {fmt(Sr)}  17 / 100 = {fmt(Profit)}'),
        (f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}',
         f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}'),
        ('НДС = (4464,36 + 758,94)  20 / 100 = 1044,66',
         f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}'),
        ('НДС = (3211,18 + 545,90)  20 / 100 = 751,42',
         f'НДС = ({fmt(Sr)} + {fmt(Profit)})  20 / 100 = {fmt(NDS)}'),
        ('себестоимость 4464,36 руб. и предполагаемую отпускную цену – 6267,96',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        ('себестоимость 3211,18 руб. и предполагаемую отпускную цену – 4508,50',
         f'себестоимость {fmt(Sr)} руб. и предполагаемую отпускную цену – {fmt(Co)}'),
        ('чистая прибыль составляет 758,94', f'чистая прибыль составляет {fmt(Profit)}'),
        ('чистая прибыль составляет 545,90', f'чистая прибыль составляет {fmt(Profit)}'),
        ('НР = 7 / 100  2410,42', f'НР = 7 / 100  {fmt(Zp_osn)}'),
        ('НР = 7 / 100  1673,04', f'НР = 7 / 100  {fmt(Zp_osn)}'),
        ('ПрЗ = 5 / 100  2410,42', f'ПрЗ = 5 / 100  {fmt(Zp_osn)}'),
        ('ПрЗ = 5 / 100  1673,04', f'ПрЗ = 5 / 100  {fmt(Zp_osn)}'),
        ('Тн = 102', f'Тн = {Tn}'),
        ('109,14 человеко-дней', f'{fmt(To)} человеко-дней'),
        ('50,93', fmt(Tut)),
    ]
    for p in doc.paragraphs:
        if 'Суммарный объём V0' in p.text and 'Woody' in p.text:
            set_paragraph(p, V0_DETAIL)
            continue
        text = p.text
        for old, new in replacements:
            text = text.replace(old, new)
        if text != p.text:
            set_paragraph(p, text)


def main():
    sources = [Path('экономика1_v2.docx'), Path('экономика1_updated.docx'), Path('экономика1.docx')]
    src = next((p for p in sources if p.exists()), sources[0])
    doc = Document(src)
    update_tables(doc)
    replace_paragraphs(doc)

    targets = [Path('экономика1_v2.docx'), Path('экономика1_v3.docx')]
    saved = None
    for out in targets:
        try:
            doc.save(out)
            saved = str(out)
            break
        except PermissionError:
            continue
    if not saved:
        raise PermissionError('Закройте Word и повторите')

    print(f'Saved: {saved}')
    print(f'Tn={Tn} Tut={fmt(Tut)} Chr={fmt(Chr)} Sr={fmt(Sr)} Co={fmt(Co)}')


if __name__ == '__main__':
    main()
