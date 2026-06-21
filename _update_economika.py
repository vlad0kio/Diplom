# -*- coding: utf-8 -*-
"""Обновление экономика.docx под проект Woody."""
from pathlib import Path
from docx import Document

# --- Расчётные показатели проекта Woody ---
V0 = 5128
Tn = 102
Ksl = 0.07
Kn = 0.7
Kt = 0.8
To = round(Tn + Tn * Ksl, 2)  # 109.14

dst = [0.10, 0.15, 0.25, 0.30, 0.20]
Tut_stages = [round(d * Kn * Kt * To, 2) for d in dst]
Tut = round(sum(Tut_stages), 2)  # 61.11

Fef = 229
Tplan = 0.25
Chr = round(Tut / (Tplan * Fef), 2)

days = Tut
Zp_osn = round(39.44 * days * 1.2, 2)
Zp_dop = round(Zp_osn * 17 / 100, 2)
Osz = round((Zp_osn + Zp_dop) * 35 / 100, 2)
M = 31.80
VRmash = round(1.1 * V0 / 100 * 6, 2)
PrZ = round(Zp_osn * 5 / 100, 2)
NR = round(Zp_osn * 7 / 100, 2)
Sr = round(Zp_osn + Zp_dop + Osz + M + VRmash + PrZ + NR, 2)
Profit = round(Sr * 17 / 100, 2)
NDS = round((Sr + Profit) * 20 / 100, 2)
Co = round(Sr + Profit + NDS, 2)

REPLACEMENTS = [
    ('4199', str(V0)),
    ('93 человеко-дня', f'{Tn} человеко-дня'),
    ('Тн = 93', f'Тн = {Tn}'),
    ('93  + (93 × 0,07) = 99,51', f'{Tn}  + ({Tn} × 0,07) = {str(To).replace(".", ",")}'),
    ('99,51 человеко-дней', f'{str(To).replace(".", ",")} человеко-дней'),
    ('5,57', str(Tut_stages[0]).replace('.', ',')),
    ('8,36', str(Tut_stages[1]).replace('.', ',')),
    ('13,93', str(Tut_stages[2]).replace('.', ',')),
    ('16,72', str(Tut_stages[3]).replace('.', ',')),
    ('11,15', str(Tut_stages[4]).replace('.', ',')),
    ('55,73 / (0,25 × 229) = 0,97', f'{str(days).replace(".", ",")} / (0,25 × 229) = {str(Chr).replace(".", ",")}'),
    ('55,73', str(days).replace('.', ',')),
    ('2637,59', str(Zp_osn).replace('.', ',')),
    ('448,39', str(Zp_dop).replace('.', ',')),
    ('1080,09', str(Osz).replace('.', ',')),
    ('29,40', str(M).replace('.', ',')),
    ('277,13', str(VRmash).replace('.', ',')),
    ('131,88', str(PrZ).replace('.', ',')),
    ('184,63', str(NR).replace('.', ',')),
    ('4789,11', str(Sr).replace('.', ',')),
    ('814,15', str(Profit).replace('.', ',')),
    ('1120,65', str(NDS).replace('.', ',')),
    ('6723,91', str(Co).replace('.', ',')),
    (
        'приложение для автоматизации учёта сотрудников волейбольного клуба «Легион»',
        'веб-приложение «Социальная сеть для любителей деревообработки» (Woody)',
    ),
    (
        'имеет себестоимость 4789,11 руб. и предполагаемую отпускную цену – 6723,91 руб. '
        'Рассчитанная чистая прибыль составляет 814,15 руб., что позволяет говорить об актуальности '
        'разработки данного программного продукта и его полной окупаемости уже в 2027 году.',
        f'имеет себестоимость {str(Sr).replace(".", ",")} руб. и предполагаемую отпускную цену – '
        f'{str(Co).replace(".", ",")} руб. Рассчитанная чистая прибыль составляет '
        f'{str(Profit).replace(".", ",")} руб., что позволяет говорить об актуальности разработки '
        f'данного программного продукта и его полной окупаемости при внедрении в 2026 году.',
    ),
    ('окупаемости уже в 2027 году.', 'окупаемости при внедрении в 2026 году.'),
    ('ЗП доп\n8 %', 'ЗП доп\n17 %'),
]

INTRO_ADDITION = (
    'Разрабатываемое программное средство представляет собой веб-приложение социальной сети '
    'для любителей деревообработки с модулями ленты постов, профилей, друзей и подписок, '
    'личных сообщений, каталога товаров мастеров, уведомлений, поиска и модерации контента.'
)

V0_DETAIL = (
    'Объём функций программного средства Woody сформирован по основным подсистемам: '
    'регистрация и авторизация (245), профиль пользователя (315), публикация постов (425), '
    'лента и взаимодействие с постами (385), друзья и подписки (445), личные сообщения (520), '
    'уведомления (235), поиск мастеров (275), каталог товаров (465), отзывы (260), '
    'модерация и жалобы (380), настройки и карта магазина (355), общие компоненты интерфейса (295). '
    f'Суммарный объём V0 = {V0} условных машино-команд.'
)


def replace_in_text(text: str) -> str:
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    return text


def replace_in_paragraph(paragraph):
    if not paragraph.text.strip():
        return
    full = paragraph.text
    new_full = replace_in_text(full)
    if new_full == full:
        return
    if paragraph.runs:
        paragraph.runs[0].text = new_full
        for run in paragraph.runs[1:]:
            run.text = ''
    else:
        paragraph.text = new_full


def replace_in_table(table):
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                replace_in_paragraph(paragraph)


def main():
    src = Path('экономика.docx')
    doc = Document(src)

    # Вставка описания проекта после первого абзаца раздела
    inserted = False
    for i, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if not inserted and text.startswith('Программные средства вычислительной'):
            new_p = paragraph.insert_paragraph_before(INTRO_ADDITION)
            new_p.style = paragraph.style
            inserted = True
        if text == 'V0 = 4199 команд.':
            paragraph.text = V0_DETAIL
        else:
            replace_in_paragraph(paragraph)

    for table in doc.tables:
        replace_in_table(table)

    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            if not cells:
                continue
            if cells[0] == 'Флешка':
                row.cells[0].text = 'USB-накопитель'
            if cells[0] == 'Итого' and len(cells) >= 4:
                row.cells[-1].text = str(M).replace('.', ',')
            if cells[0] == 'Лист А1':
                row.cells[0].text = 'Чертёж модели данных А1'
            if 'Нормативная трудоемкость' in cells[0]:
                row.cells[-1].text = str(Tn)
            if cells[0] == 'Дополнительная заработная плата' and len(cells) >= 3:
                row.cells[2].text = '17 %'

    for paragraph in doc.paragraphs:
        if 'окупаемости уже в 2027 году' in paragraph.text:
            replace_in_paragraph(paragraph)

    out = Path('экономика_Woody.docx')
    try:
        doc.save(src)
        saved_as = str(src)
    except PermissionError:
        doc.save(out)
        saved_as = str(out)

    report = Path('_economika_report.txt')
    report.write_text(
        '\n'.join([
            f'V0={V0}', f'Tn={Tn}', f'To={To}', f'Tut={Tut}',
            f'Zp_osn={Zp_osn}', f'Sr={Sr}', f'Co={Co}',
            f'File saved: {saved_as}',
        ]),
        encoding='utf-8',
    )


if __name__ == '__main__':
    main()
