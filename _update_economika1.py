# -*- coding: utf-8 -*-
"""экономика1: V0=5128, меньше людей, ниже стоимость."""
from pathlib import Path
from docx import Document

# V0 = 5128 (объём по подсистемам Woody), Tn снижена за счёт Django/типовых модулей
V0 = 5128
Tn = 85
Kn = 0.7
Kt = 0.8
To = round(Tn * 1.07, 2)

dst = [0.10, 0.15, 0.25, 0.30, 0.20]
Tut_stages = [round(d * Kn * Kt * To, 2) for d in dst]
Tut = round(sum(Tut_stages), 2)

Fef = 229
Tplan = 0.25
Chr = round(Tut / (Tplan * Fef), 2)

days = Tut
Zp_osn = round(39.44 * days * 1.2, 2)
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
    f'Нормативная трудоёмкость снижена (Тн = {Tn} чел.-дн.) за счёт использования '
    'фреймворка Django, готовых компонентов аутентификации и типовых шаблонов интерфейса.'
)

fmt = lambda x: str(x).replace('.', ',')

# Замены от предыдущих версий (4199/93 и 5128/102)
REPLACEMENTS = [
    ('4199', str(V0)),
    ('5128', str(V0)),
    ('93 человеко-дня', f'{Tn} человеко-дня'),
    ('102 человеко-дня', f'{Tn} человеко-дня'),
    ('Тн = 93', f'Тн = {Tn}'),
    ('Тн = 102', f'Тн = {Tn}'),
    ('93  + (93 × 0,07) = 99,51', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
    ('102  + (102 × 0,07) = 109,14', f'{Tn}  + ({Tn} × 0,07) = {fmt(To)}'),
    ('99,51 человеко-дней', f'{fmt(To)} человеко-дней'),
    ('109,14 человеко-дней', f'{fmt(To)} человеко-дней'),
    ('5,57', fmt(Tut_stages[0])),
    ('6,11', fmt(Tut_stages[0])),
    ('8,36', fmt(Tut_stages[1])),
    ('9,17', fmt(Tut_stages[1])),
    ('13,93', fmt(Tut_stages[2])),
    ('15,28', fmt(Tut_stages[2])),
    ('16,72', fmt(Tut_stages[3])),
    ('18,34', fmt(Tut_stages[3])),
    ('11,15', fmt(Tut_stages[4])),
    ('12,22', fmt(Tut_stages[4])),
    ('55,73 / (0,25 × 229) = 0,97', f'{fmt(days)} / (0,25 × 229) = {fmt(Chr)}'),
    ('61,12 / (0,25 × 229) = 1,07', f'{fmt(days)} / (0,25 × 229) = {fmt(Chr)}'),
    ('55,73', fmt(days)),
    ('61,12', fmt(days)),
    ('2637,59', fmt(Zp_osn)),
    ('2892,69', fmt(Zp_osn)),
    ('448,39', fmt(Zp_dop)),
    ('491,76', fmt(Zp_dop)),
    ('1080,09', fmt(Osz)),
    ('1184,56', fmt(Osz)),
    ('277,13', fmt(VRmash)),
    ('338,45', fmt(VRmash)),
    ('131,88', fmt(PrZ)),
    ('144,63', fmt(PrZ)),
    ('184,63', fmt(NR)),
    ('202,49', fmt(NR)),
    ('4789,11', fmt(Sr)),
    ('5286,38', fmt(Sr)),
    ('814,15', fmt(Profit)),
    ('898,68', fmt(Profit)),
    ('1120,65', fmt(NDS)),
    ('1237,01', fmt(NDS)),
    ('6723,91', fmt(Co)),
    ('7422,07', fmt(Co)),
]

OLD_V0_MARKERS = ('Объём функций программного средства Woody', 'Суммарный объём V0')


def replace_in_text(text: str) -> str:
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    return text


def set_paragraph_text(paragraph, text):
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ''
    else:
        paragraph.text = text


def replace_in_paragraph(paragraph):
    if not paragraph.text.strip():
        return
    full = paragraph.text
    if all(m in full for m in OLD_V0_MARKERS):
        set_paragraph_text(paragraph, V0_DETAIL)
        return
    new_full = replace_in_text(full)
    if new_full != full:
        set_paragraph_text(paragraph, new_full)


def replace_in_table(table):
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                replace_in_paragraph(paragraph)


def update_doc(path: Path):
    doc = Document(path)
    for paragraph in doc.paragraphs:
        replace_in_paragraph(paragraph)
    for table in doc.tables:
        replace_in_table(table)
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            if not cells:
                continue
            if 'Нормативная трудоемкость' in cells[0]:
                row.cells[-1].text = str(Tn)
            if len(cells) >= 4 and cells[1] == 'V0':
                row.cells[-1].text = str(V0)
            if cells[0] == 'Итого' and len(cells) >= 4:
                row.cells[-1].text = fmt(M)
    return doc


def main():
    targets = [Path('экономика1.docx'), Path('экономика1_updated.docx')]
    src = next((p for p in targets if p.exists()), Path('экономика1.docx'))
    doc = update_doc(src)
    try:
        doc.save(src)
        saved = str(src)
    except PermissionError:
        out = Path('экономика1_updated.docx')
        doc.save(out)
        saved = str(out)
    print(f'Saved: {saved}')
    print(f'V0={V0} Tn={Tn} Tut={Tut} Chr={Chr} Sr={Sr} Co={Co}')


if __name__ == '__main__':
    main()
