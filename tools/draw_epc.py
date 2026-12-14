#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор EPC-диаграмм для ЛР №6 «Служба доставки еды».
Стиль — как в Business Studio (рис. 6.40 методички).
Все диаграммы строго соответствуют правилам моделирования EPC.
"""
from PIL import Image, ImageDraw, ImageFont
import os

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

C_EVENT   = (245, 166, 35)
C_EVENT_E = (180, 110, 10)
C_FUNC    = (139, 220, 90)
C_FUNC_E  = (90, 160, 50)
C_PERF    = (250, 225, 70)
C_PERF_E  = (190, 160, 30)
C_IS      = (150, 200, 240)
C_IS_E    = (80, 130, 180)
C_DB      = (200, 200, 200)
C_DB_E    = (130, 130, 130)
C_DOC     = (110, 210, 200)
C_DOC_E   = (60, 150, 145)
C_OP      = (190, 190, 190)
C_OP_E    = (110, 110, 110)
C_IFACE   = (210, 210, 210)
C_IFACE_E = (120, 120, 120)
C_ARROW   = (40, 40, 40)
C_TEXT    = (20, 20, 20)
C_BG      = (255, 255, 255)
C_TITLE   = (30, 60, 110)

def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_centered(draw, cx, cy, text, fnt, fill=C_TEXT, max_w=200):
    lines = wrap(draw, text, fnt, max_w)
    lh = fnt.size + 4
    total = lh * len(lines)
    y = cy - total / 2 + lh / 2
    for ln in lines:
        draw.text((cx, y), ln, font=fnt, fill=fill, anchor="mm")
        y += lh

def hexagon_points(cx, cy, w, h):
    hw, hh = w / 2, h / 2
    inset = w * 0.16
    return [(cx - hw, cy), (cx - hw + inset, cy - hh), (cx + hw - inset, cy - hh),
            (cx + hw, cy), (cx + hw - inset, cy + hh), (cx - hw + inset, cy + hh)]

def draw_event(draw, cx, cy, w, h, text, iface=False, fsize=15):
    pts = hexagon_points(cx, cy, w, h)
    fill = C_IFACE if iface else C_EVENT
    edge = C_IFACE_E if iface else C_EVENT_E
    draw.polygon(pts, fill=fill, outline=edge, width=2)
    ax, ay = cx - w/2 + 22, cy - h/2 + 12
    draw.line([(ax, ay), (ax+14, ay)], fill=edge, width=2)
    draw.polygon([(ax+14, ay-3), (ax+14, ay+3), (ax+19, ay)], fill=edge)
    draw_centered(draw, cx, cy+2, text, font(fsize), max_w=w-56)

def draw_box(draw, cx, cy, w, h, text, fill, edge, fsize=15, radius=14, icon=None):
    x0, y0, x1, y1 = cx-w/2, cy-h/2, cx+w/2, cy+h/2
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=edge, width=2)
    if icon == "person":
        px, py = x0+18, y0+16
        draw.ellipse([px-5, py-5, px+5, py+5], fill=edge)
        draw.arc([px-8, py+2, px+8, py+16], 180, 360, fill=edge, width=2)
    elif icon == "monitor":
        mx, my = x0+12, y0+10
        draw.rectangle([mx, my, mx+16, my+11], outline=edge, width=2)
        draw.line([(mx+8, my+11), (mx+8, my+15)], fill=edge, width=2)
        draw.line([(mx+3, my+15), (mx+13, my+15)], fill=edge, width=2)
    elif icon == "doc":
        dx, dy = x0+12, y0+10
        draw.rectangle([dx, dy, dx+14, dy+16], outline=edge, width=2)
        draw.line([(dx+3, dy+5), (dx+11, dy+5)], fill=edge, width=1)
        draw.line([(dx+3, dy+9), (dx+11, dy+9)], fill=edge, width=1)
    elif icon == "db":
        dx, dy = x0+12, y0+10
        draw.ellipse([dx, dy, dx+16, dy+6], outline=edge, width=2)
        draw.line([(dx, dy+3), (dx, dy+13)], fill=edge, width=2)
        draw.line([(dx+16, dy+3), (dx+16, dy+13)], fill=edge, width=2)
        draw.arc([dx, dy+10, dx+16, dy+16], 0, 180, fill=edge, width=2)
    elif icon == "func":
        fx, fy = x0+12, y0+10
        draw.line([(fx, fy+6), (fx+6, fy+6)], fill=edge, width=2)
        draw.polygon([(fx+6, fy+3), (fx+6, fy+9), (fx+11, fy+6)], fill=edge)
    draw_centered(draw, cx, cy+2, text, font(fsize), max_w=w-30)

def draw_operator(draw, cx, cy, label, r=26):
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=C_OP, outline=C_OP_E, width=2)
    draw.text((cx, cy), label, font=font(15, bold=True), fill=(30,30,30), anchor="mm")

def arrow_head(draw, x, y, direction="down"):
    s = 7
    if direction == "down":
        pts = [(x, y), (x-s, y-2*s), (x+s, y-2*s)]
    elif direction == "up":
        pts = [(x, y), (x-s, y+2*s), (x+s, y+2*s)]
    elif direction == "left":
        pts = [(x, y), (x+2*s, y-s), (x+2*s, y+s)]
    elif direction == "right":
        pts = [(x, y), (x-2*s, y-s), (x-2*s, y+s)]
    draw.polygon(pts, fill=C_ARROW)

def arrow_v(draw, x, y0, y1):
    draw.line([(x, y0), (x, y1)], fill=C_ARROW, width=2)
    arrow_head(draw, x, y1, "down")

def arrow_elbow_down(draw, x_from, y_from, x_to, y_to):
    mid_y = (y_from + y_to) / 2
    draw.line([(x_from, y_from), (x_from, mid_y)], fill=C_ARROW, width=2)
    draw.line([(x_from, mid_y), (x_to, mid_y)], fill=C_ARROW, width=2)
    draw.line([(x_to, mid_y), (x_to, y_to)], fill=C_ARROW, width=2)
    arrow_head(draw, x_to, y_to, "down")

def link_obj(draw, x0, y0, x1, y1):
    draw.line([(x0, y0), (x1, y1)], fill=C_ARROW, width=2)

def title_block(draw, W, title, subtitle):
    draw.text((W//2, 42), title, font=font(30, bold=True), fill=C_TITLE, anchor="mm")
    draw.text((W//2, 78), subtitle, font=font(16), fill=(90,90,90), anchor="mm")
    draw.line([(60, 104), (W-60, 104)], fill=(200,200,200), width=2)

def legend(draw, x, y):
    items = [
        ("Событие", C_EVENT, C_EVENT_E, "hex"),
        ("Функция", C_FUNC, C_FUNC_E, "box"),
        ("Исполнитель", C_PERF, C_PERF_E, "box"),
        ("ИС / модуль ИС", C_IS, C_IS_E, "box"),
        ("БД / термин / информация", C_DB, C_DB_E, "box"),
        ("Эл. документ", C_DOC, C_DOC_E, "box"),
        ("Оператор AND / OR / XOR", C_OP, C_OP_E, "op"),
        ("Интерфейс процесса", C_IFACE, C_IFACE_E, "hex"),
    ]
    draw.text((x, y), "Легенда:", font=font(15, bold=True), fill=C_TEXT)
    y += 26
    for name, fill, edge, kind in items:
        if kind == "hex":
            pts = hexagon_points(x+34, y, 68, 26)
            draw.polygon(pts, fill=fill, outline=edge, width=2)
        elif kind == "op":
            draw.ellipse([x+8, y-13, x+60, y+13], fill=fill, outline=edge, width=2)
            draw.text((x+34, y), "XOR", font=font(11, bold=True), fill=(30,30,30), anchor="mm")
        else:
            draw.rounded_rectangle([x+4, y-13, x+64, y+13], radius=8, fill=fill, outline=edge, width=2)
        draw.text((x+76, y), name, font=font(13), fill=C_TEXT, anchor="lm")
        y += 32

# Раскладка: W=2000, центр=1000, левая ветвь=600, правая=1400,
# левые объекты x=220, правые объекты x=1780. Петли — по полям x=120 / x=1880.

def epc1(path):
    W, H = 2000, 2420
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)
    title_block(d, W, "EPC-1. Процесс «Приём заказов»",
                "САБП · Мобильное приложение · БД заказов · SMS-шлюз")
    legend(d, 60, H - 330)

    N = {
        "E0":  (1000, 210, 320, 64),
        "F1":  (1000, 350, 320, 64),
        "E1":  (1000, 490, 320, 64),
        "F2":  (1000, 630, 320, 64),
        "XOR1":(1000, 770, 52, 52),
        "E2a": (600, 910, 320, 64),
        "F3":  (600, 1050, 320, 64),
        "E3":  (600, 1190, 320, 64),
        "E2b": (1400, 910, 320, 64),
        "F4":  (1400, 1050, 320, 64),
        "E4":  (1400, 1190, 320, 64),
        "AND1":(1400, 1330, 52, 52),
        "F5":  (1150, 1470, 280, 64),
        "F6":  (1500, 1470, 280, 64),
        "AND2":(1400, 1610, 52, 52),
        "E5":  (1400, 1750, 320, 64),
        "F7":  (1400, 1890, 320, 64),
        "E6":  (1400, 2030, 320, 64),
    }
    O = {
        "perf_client": (220, 350, 220, 52, "Клиент"),
        "is_app":      (1780, 350, 220, 52, "Мобильное приложение"),
        "doc_req":     (1780, 490, 220, 52, "Заявка (эл. документ)"),
        "perf_oper":   (220, 630, 220, 52, "Оператор"),
        "is_sabp1":    (1780, 630, 220, 52, "САБП"),
        "db_orders":   (1780, 1050, 220, 52, "БД заказов"),
        "doc_order":   (1780, 1190, 220, 52, "Заказ (эл. документ)"),
        "is_sms":      (780, 1470, 220, 52, "SMS-шлюз"),
        "term_paid":   (1780, 1470, 220, 52, "Термин: Оплачен"),
        "doc_notify":  (220, 1190, 220, 52, "Уведомление (эл. документ)"),
    }

    def cx(k): return N[k][0]
    def top(k): return N[k][1] - N[k][3]/2
    def bot(k): return N[k][1] + N[k][3]/2
    arrow_v(d, cx("E0"), bot("E0"), top("F1"))
    arrow_v(d, cx("F1"), bot("F1"), top("E1"))
    arrow_v(d, cx("E1"), bot("E1"), top("F2"))
    arrow_v(d, cx("F2"), bot("F2"), top("XOR1"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E2a"), top("E2a"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E2b"), top("E2b"))
    arrow_v(d, cx("E2a"), bot("E2a"), top("F3"))
    arrow_v(d, cx("F3"), bot("F3"), top("E3"))
    arrow_v(d, cx("E2b"), bot("E2b"), top("F4"))
    arrow_v(d, cx("F4"), bot("F4"), top("E4"))
    arrow_v(d, cx("E4"), bot("E4"), top("AND1"))
    arrow_elbow_down(d, cx("AND1"), bot("AND1"), cx("F5"), top("F5"))
    arrow_elbow_down(d, cx("AND1"), bot("AND1"), cx("F6"), top("F6"))
    arrow_elbow_down(d, cx("F5"), bot("F5"), cx("AND2"), top("AND2"))
    arrow_elbow_down(d, cx("F6"), bot("F6"), cx("AND2"), top("AND2"))
    arrow_v(d, cx("AND2"), bot("AND2"), top("E5"))
    arrow_v(d, cx("E5"), bot("E5"), top("F7"))
    arrow_v(d, cx("F7"), bot("F7"), top("E6"))

    draw_event(d, *N["E0"], "Клиент оформил заявку")
    draw_box(d, *N["F1"], "Заполнение формы заявки", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E1"], "Заявка поступила в систему")
    draw_box(d, *N["F2"], "Проверка заявки на корректность", C_FUNC, C_FUNC_E, icon="func")
    draw_operator(d, N["XOR1"][0], N["XOR1"][1], "XOR")
    draw_event(d, *N["E2a"], "Заявка оформлена некорректно")
    draw_box(d, *N["F3"], "Отказ в оказании услуги", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E3"], "Клиент уведомлён об отказе")
    draw_event(d, *N["E2b"], "Заявка оформлена корректно")
    draw_box(d, *N["F4"], "Формирование заказа и проверка оплаты", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E4"], "Заказ сформирован, оплата подтверждена")
    draw_operator(d, N["AND1"][0], N["AND1"][1], "AND")
    draw_box(d, *N["F5"], "Уведомление клиента о подтверждении", C_FUNC, C_FUNC_E, icon="func")
    draw_box(d, *N["F6"], "Регистрация заказа в БД", C_FUNC, C_FUNC_E, icon="func")
    draw_operator(d, N["AND2"][0], N["AND2"][1], "AND")
    draw_event(d, *N["E5"], "Заказ подтверждён и зарегистрирован")
    draw_box(d, *N["F7"], "Передача заказа на распределение", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E6"], "Заказ передан на распределение", iface=True)

    def obox(k, fill, edge, icon=None):
        x, y, w, h, t = O[k]
        draw_box(d, x, y, w, h, t, fill, edge, fsize=13, radius=10, icon=icon)
    obox("perf_client", C_PERF, C_PERF_E, "person")
    obox("is_app", C_IS, C_IS_E, "monitor")
    obox("doc_req", C_DOC, C_DOC_E, "doc")
    obox("perf_oper", C_PERF, C_PERF_E, "person")
    obox("is_sabp1", C_IS, C_IS_E, "monitor")
    obox("db_orders", C_DB, C_DB_E, "db")
    obox("doc_order", C_DOC, C_DOC_E, "doc")
    obox("is_sms", C_IS, C_IS_E, "monitor")
    obox("term_paid", C_DB, C_DB_E)
    obox("doc_notify", C_DOC, C_DOC_E, "doc")

    def fx(k): return N[k][0] - N[k][2]/2
    def fxr(k): return N[k][0] + N[k][2]/2
    def fy(k): return N[k][1]
    def ox(k): return O[k][0] + O[k][2]/2
    def oxl(k): return O[k][0] - O[k][2]/2
    def oy(k): return O[k][1]
    link_obj(d, fx("F1"), fy("F1"), ox("perf_client"), oy("perf_client"))
    link_obj(d, fxr("F1"), fy("F1"), oxl("is_app"), oy("is_app"))
    link_obj(d, fxr("E1"), fy("E1"), oxl("doc_req"), oy("doc_req"))
    link_obj(d, fx("F2"), fy("F2"), ox("perf_oper"), oy("perf_oper"))
    link_obj(d, fxr("F2"), fy("F2"), oxl("is_sabp1"), oy("is_sabp1"))
    link_obj(d, fxr("F4"), fy("F4"), oxl("db_orders"), oy("db_orders"))
    link_obj(d, fxr("E4"), fy("E4"), oxl("doc_order"), oy("doc_order"))
    link_obj(d, fx("F5"), fy("F5"), ox("is_sms"), oy("is_sms"))
    link_obj(d, fxr("F6"), fy("F6"), oxl("term_paid"), oy("term_paid"))
    link_obj(d, fx("E3"), fy("E3"), ox("doc_notify"), oy("doc_notify"))

    d.text((W//2, H-40), "Стартовое событие — «Клиент оформил заявку»; конечные — «Клиент уведомлён об отказе» и «Заказ передан на распределение» (интерфейс к EPC-2).",
           font=font(14), fill=(90,90,90), anchor="mm")
    img.save(path, dpi=(200, 200))
    print("saved", path)

def epc2(path):
    W, H = 2000, 2220
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)
    title_block(d, W, "EPC-2. Процесс «Распределение по курьерам»",
                "САБП · ГИС · БД курьеров · СЭДО")
    legend(d, 60, H - 330)

    N = {
        "E0":  (1000, 210, 340, 64),
        "XORM":(1000, 350, 52, 52),
        "F1":  (1000, 490, 340, 64),
        "XOR1":(1000, 630, 52, 52),
        "E1a": (600, 770, 320, 64),
        "F2":  (600, 910, 320, 64),
        "E2":  (600, 1050, 320, 64),
        "E1b": (1400, 770, 320, 64),
        "F3":  (1400, 910, 320, 64),
        "E3":  (1400, 1050, 320, 64),
        "F4":  (1400, 1190, 320, 64),
        "E4":  (1400, 1330, 320, 64),
        "F5":  (1400, 1470, 320, 64),
        "E5":  (1400, 1610, 340, 64),
    }
    O = {
        "is_sabp":  (1780, 490, 220, 52, "САБП"),
        "db_cour":  (1780, 630, 220, 52, "БД курьеров"),
        "term_free":(1780, 910, 220, 52, "Термин: Свободный"),
        "is_gis":   (1780, 1050, 220, 52, "ГИС"),
        "perf_disp":(220, 1190, 220, 52, "Диспетчер"),
        "doc_naryad":(1780, 1330, 220, 52, "Наряд на доставку"),
        "is_sedo":  (1780, 1470, 220, 52, "СЭДО"),
    }

    def cx(k): return N[k][0]
    def top(k): return N[k][1] - N[k][3]/2
    def bot(k): return N[k][1] + N[k][3]/2
    arrow_v(d, cx("E0"), bot("E0"), top("XORM"))
    arrow_v(d, cx("XORM"), bot("XORM"), top("F1"))
    arrow_v(d, cx("F1"), bot("F1"), top("XOR1"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E1a"), top("E1a"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E1b"), top("E1b"))
    arrow_v(d, cx("E1a"), bot("E1a"), top("F2"))
    arrow_v(d, cx("F2"), bot("F2"), top("E2"))
    # петля E2 -> XORM по левому полю (x=120): от левого края E2 влево, вверх, вправо в левый край XORM
    e2_left = cx("E2") - N["E2"][2]/2
    e2_y = N["E2"][1]
    xm_left = cx("XORM") - 26
    xm_y = N["XORM"][1]
    d.line([(e2_left, e2_y), (120, e2_y)], fill=C_ARROW, width=2)
    d.line([(120, e2_y), (120, xm_y)], fill=C_ARROW, width=2)
    d.line([(120, xm_y), (xm_left, xm_y)], fill=C_ARROW, width=2)
    arrow_head(d, xm_left, xm_y, "right")
    arrow_v(d, cx("E1b"), bot("E1b"), top("F3"))
    arrow_v(d, cx("F3"), bot("F3"), top("E3"))
    arrow_v(d, cx("E3"), bot("E3"), top("F4"))
    arrow_v(d, cx("F4"), bot("F4"), top("E4"))
    arrow_v(d, cx("E4"), bot("E4"), top("F5"))
    arrow_v(d, cx("F5"), bot("F5"), top("E5"))

    draw_event(d, *N["E0"], "Заказ передан на распределение", iface=True)
    draw_operator(d, N["XORM"][0], N["XORM"][1], "XOR")
    draw_box(d, *N["F1"], "Проверка наличия свободных курьеров", C_FUNC, C_FUNC_E, icon="func")
    draw_operator(d, N["XOR1"][0], N["XOR1"][1], "XOR")
    draw_event(d, *N["E1a"], "Нет свободных курьеров")
    draw_box(d, *N["F2"], "Постановка заказа в очередь ожидания", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E2"], "Заказ в очереди ожидания")
    draw_event(d, *N["E1b"], "Есть свободные курьеры")
    draw_box(d, *N["F3"], "Расчёт расстояния до курьеров", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E3"], "Расстояние рассчитано")
    draw_box(d, *N["F4"], "Назначение ближайшего курьера", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E4"], "Курьер назначен")
    draw_box(d, *N["F5"], "Уведомление курьера и клиента", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E5"], "Заказ передан на доставку", iface=True)

    def obox(k, fill, edge, icon=None):
        x, y, w, h, t = O[k]
        draw_box(d, x, y, w, h, t, fill, edge, fsize=13, radius=10, icon=icon)
    obox("is_sabp", C_IS, C_IS_E, "monitor")
    obox("db_cour", C_DB, C_DB_E, "db")
    obox("term_free", C_DB, C_DB_E)
    obox("is_gis", C_IS, C_IS_E, "monitor")
    obox("perf_disp", C_PERF, C_PERF_E, "person")
    obox("doc_naryad", C_DOC, C_DOC_E, "doc")
    obox("is_sedo", C_IS, C_IS_E, "monitor")

    def fx(k): return N[k][0] - N[k][2]/2
    def fxr(k): return N[k][0] + N[k][2]/2
    def fy(k): return N[k][1]
    def ox(k): return O[k][0] + O[k][2]/2
    def oxl(k): return O[k][0] - O[k][2]/2
    def oy(k): return O[k][1]
    link_obj(d, fxr("F1"), fy("F1"), oxl("is_sabp"), oy("is_sabp"))
    link_obj(d, fxr("XOR1"), fy("XOR1"), oxl("db_cour"), oy("db_cour"))
    link_obj(d, fxr("F3"), fy("F3"), oxl("term_free"), oy("term_free"))
    link_obj(d, fxr("E3"), fy("E3"), oxl("is_gis"), oy("is_gis"))
    link_obj(d, fx("F4"), fy("F4"), ox("perf_disp"), oy("perf_disp"))
    link_obj(d, fxr("E4"), fy("E4"), oxl("doc_naryad"), oy("doc_naryad"))
    link_obj(d, fxr("F5"), fy("F5"), oxl("is_sedo"), oy("is_sedo"))

    d.text((W//2, H-40), "Стартовое событие — интерфейс от EPC-1; конечное — интерфейс к EPC-3. Петля «очередь → повторная проверка» оформлена XOR-слиянием событий.",
           font=font(14), fill=(90,90,90), anchor="mm")
    img.save(path, dpi=(200, 200))
    print("saved", path)

def epc3(path):
    W, H = 2000, 2320
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)
    title_block(d, W, "EPC-3. Процесс «Отслеживание доставки»",
                "ГИС · Система трекинга курьеров · САБП")
    legend(d, 60, H - 330)

    N = {
        "E0":  (1000, 210, 340, 64),
        "F1":  (1000, 350, 340, 64),
        "E1":  (1000, 490, 320, 64),
        "F2":  (1000, 630, 320, 64),
        "E2":  (1000, 770, 320, 64),
        "XORM":(1000, 910, 52, 52),
        "F3":  (1000, 1050, 340, 64),
        "E3":  (1000, 1190, 320, 64),
        "XOR1":(1000, 1330, 52, 52),
        "E4a": (600, 1470, 320, 64),
        "F4":  (600, 1610, 320, 64),
        "E4":  (600, 1750, 320, 64),
        "F5":  (600, 1890, 320, 64),
        "E5":  (600, 2030, 320, 64),
        "E4b": (1400, 1470, 320, 64),
        "F6":  (1400, 1610, 320, 64),
        "E6":  (1400, 1750, 320, 64),
    }
    O = {
        "perf_cook": (220, 350, 220, 52, "Повар"),
        "perf_store":(220, 630, 220, 52, "Кладовщик"),
        "is_track":  (1780, 1050, 240, 52, "Система трекинга"),
        "is_gis":    (1780, 1190, 220, 52, "ГИС"),
        "info_coord":(1780, 1330, 240, 52, "Координаты курьера"),
        "perf_cour": (220, 1050, 220, 52, "Курьер"),
        "doc_act":   (1780, 1890, 220, 52, "Акт доставки"),
        "term_way":  (1780, 1750, 220, 52, "Термин: В пути"),
    }

    def cx(k): return N[k][0]
    def top(k): return N[k][1] - N[k][3]/2
    def bot(k): return N[k][1] + N[k][3]/2
    arrow_v(d, cx("E0"), bot("E0"), top("F1"))
    arrow_v(d, cx("F1"), bot("F1"), top("E1"))
    arrow_v(d, cx("E1"), bot("E1"), top("F2"))
    arrow_v(d, cx("F2"), bot("F2"), top("E2"))
    arrow_v(d, cx("E2"), bot("E2"), top("XORM"))
    arrow_v(d, cx("XORM"), bot("XORM"), top("F3"))
    arrow_v(d, cx("F3"), bot("F3"), top("E3"))
    arrow_v(d, cx("E3"), bot("E3"), top("XOR1"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E4a"), top("E4a"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E4b"), top("E4b"))
    arrow_v(d, cx("E4a"), bot("E4a"), top("F4"))
    arrow_v(d, cx("F4"), bot("F4"), top("E4"))
    arrow_v(d, cx("E4"), bot("E4"), top("F5"))
    arrow_v(d, cx("F5"), bot("F5"), top("E5"))
    arrow_v(d, cx("E4b"), bot("E4b"), top("F6"))
    arrow_v(d, cx("F6"), bot("F6"), top("E6"))
    # петля E6 -> XORM по правому полю (x=1950, правее всех объектов)
    e6_right = cx("E6") + N["E6"][2]/2
    e6_y = N["E6"][1]
    xm_right = cx("XORM") + 26
    xm_y = N["XORM"][1]
    d.line([(e6_right, e6_y), (1950, e6_y)], fill=C_ARROW, width=2)
    d.line([(1950, e6_y), (1950, xm_y)], fill=C_ARROW, width=2)
    d.line([(1950, xm_y), (xm_right, xm_y)], fill=C_ARROW, width=2)
    arrow_head(d, xm_right, xm_y, "left")

    draw_event(d, *N["E0"], "Заказ передан на доставку", iface=True)
    draw_box(d, *N["F1"], "Приготовление заказа на кухне", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E1"], "Заказ готов к выдаче")
    draw_box(d, *N["F2"], "Выдача заказа курьеру", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E2"], "Заказ выдан курьеру")
    draw_operator(d, N["XORM"][0], N["XORM"][1], "XOR")
    draw_box(d, *N["F3"], "Перемещение курьера к клиенту", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E3"], "Курьер прибыл по адресу")
    draw_operator(d, N["XOR1"][0], N["XOR1"][1], "XOR")
    draw_event(d, *N["E4a"], "Клиент на месте")
    draw_box(d, *N["F4"], "Передача заказа клиенту", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E4"], "Заказ доставлен")
    draw_box(d, *N["F5"], "Подтверждение получения", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E5"], "Получение подтверждено")
    draw_event(d, *N["E4b"], "Клиента нет на месте")
    draw_box(d, *N["F6"], "Повторная попытка доставки", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E6"], "Требуется повторная доставка")

    def obox(k, fill, edge, icon=None):
        x, y, w, h, t = O[k]
        draw_box(d, x, y, w, h, t, fill, edge, fsize=13, radius=10, icon=icon)
    obox("perf_cook", C_PERF, C_PERF_E, "person")
    obox("perf_store", C_PERF, C_PERF_E, "person")
    obox("is_track", C_IS, C_IS_E, "monitor")
    obox("is_gis", C_IS, C_IS_E, "monitor")
    obox("info_coord", C_DB, C_DB_E)
    obox("perf_cour", C_PERF, C_PERF_E, "person")
    obox("doc_act", C_DOC, C_DOC_E, "doc")
    obox("term_way", C_DB, C_DB_E)

    def fx(k): return N[k][0] - N[k][2]/2
    def fxr(k): return N[k][0] + N[k][2]/2
    def fy(k): return N[k][1]
    def ox(k): return O[k][0] + O[k][2]/2
    def oxl(k): return O[k][0] - O[k][2]/2
    def oy(k): return O[k][1]
    link_obj(d, fx("F1"), fy("F1"), ox("perf_cook"), oy("perf_cook"))
    link_obj(d, fx("F2"), fy("F2"), ox("perf_store"), oy("perf_store"))
    link_obj(d, fxr("F3"), fy("F3"), oxl("is_track"), oy("is_track"))
    link_obj(d, fxr("E3"), fy("E3"), oxl("is_gis"), oy("is_gis"))
    link_obj(d, fxr("XOR1"), fy("XOR1"), oxl("info_coord"), oy("info_coord"))
    link_obj(d, fx("F3"), fy("F3"), ox("perf_cour"), oy("perf_cour"))
    link_obj(d, fxr("F5"), fy("F5"), oxl("doc_act"), oy("doc_act"))
    link_obj(d, fxr("E6"), fy("E6"), oxl("term_way"), oy("term_way"))

    d.text((W//2, H-40), "Стартовое событие — интерфейс от EPC-2; конечное — «Получение подтверждено». Петля повторной доставки оформлена XOR-слиянием событий.",
           font=font(14), fill=(90,90,90), anchor="mm")
    img.save(path, dpi=(200, 200))
    print("saved", path)

def epc4(path):
    W, H = 2000, 2320
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)
    title_block(d, W, "EPC-4. Процесс «Отчётность»",
                "САБП · СЭДО · БД заказов")
    legend(d, 60, H - 330)

    N = {
        "E0":  (1000, 210, 340, 64),
        "F1":  (1000, 350, 340, 64),
        "E1":  (1000, 490, 320, 64),
        "AND1":(1000, 630, 52, 52),
        "F2":  (800, 770, 320, 64),
        "F3":  (1200, 770, 320, 64),
        "AND2":(1000, 910, 52, 52),
        "E2":  (1000, 1050, 320, 64),
        "XORM":(1000, 1190, 52, 52),
        "F4":  (1000, 1330, 340, 64),
        "XOR1":(1000, 1470, 52, 52),
        "E3a": (600, 1610, 320, 64),
        "F5":  (600, 1750, 320, 64),
        "E3":  (600, 1890, 320, 64),
        "E3b": (1400, 1610, 320, 64),
        "F6":  (1400, 1750, 320, 64),
        "E4":  (1400, 1890, 320, 64),
    }
    O = {
        "is_sabp":  (1780, 350, 220, 52, "САБП"),
        "db_orders":(1780, 490, 220, 52, "БД заказов"),
        "doc_rep1": (220, 770, 220, 52, "Отчёт по заказам"),
        "doc_rep2": (1780, 770, 220, 52, "Отчёт по курьерам"),
        "is_sedo":  (1780, 1330, 220, 52, "СЭДО"),
        "perf_mgr": (220, 1330, 220, 52, "Руководитель"),
        "doc_appr": (220, 1750, 220, 52, "Утверждённый отчёт"),
    }

    def cx(k): return N[k][0]
    def top(k): return N[k][1] - N[k][3]/2
    def bot(k): return N[k][1] + N[k][3]/2
    arrow_v(d, cx("E0"), bot("E0"), top("F1"))
    arrow_v(d, cx("F1"), bot("F1"), top("E1"))
    arrow_v(d, cx("E1"), bot("E1"), top("AND1"))
    arrow_elbow_down(d, cx("AND1"), bot("AND1"), cx("F2"), top("F2"))
    arrow_elbow_down(d, cx("AND1"), bot("AND1"), cx("F3"), top("F3"))
    arrow_elbow_down(d, cx("F2"), bot("F2"), cx("AND2"), top("AND2"))
    arrow_elbow_down(d, cx("F3"), bot("F3"), cx("AND2"), top("AND2"))
    arrow_v(d, cx("AND2"), bot("AND2"), top("E2"))
    arrow_v(d, cx("E2"), bot("E2"), top("XORM"))
    arrow_v(d, cx("XORM"), bot("XORM"), top("F4"))
    arrow_v(d, cx("F4"), bot("F4"), top("XOR1"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E3a"), top("E3a"))
    arrow_elbow_down(d, cx("XOR1"), bot("XOR1"), cx("E3b"), top("E3b"))
    arrow_v(d, cx("E3a"), bot("E3a"), top("F5"))
    arrow_v(d, cx("F5"), bot("F5"), top("E3"))
    arrow_v(d, cx("E3b"), bot("E3b"), top("F6"))
    arrow_v(d, cx("F6"), bot("F6"), top("E4"))
    # петля E4 -> XORM по правому полю (x=1950, правее всех объектов)
    e4_right = cx("E4") + N["E4"][2]/2
    e4_y = N["E4"][1]
    xm_right = cx("XORM") + 26
    xm_y = N["XORM"][1]
    d.line([(e4_right, e4_y), (1950, e4_y)], fill=C_ARROW, width=2)
    d.line([(1950, e4_y), (1950, xm_y)], fill=C_ARROW, width=2)
    d.line([(1950, xm_y), (xm_right, xm_y)], fill=C_ARROW, width=2)
    arrow_head(d, xm_right, xm_y, "left")

    draw_event(d, *N["E0"], "Наступил период отчётности")
    draw_box(d, *N["F1"], "Сбор данных о заказах и доставках", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E1"], "Данные собраны")
    draw_operator(d, N["AND1"][0], N["AND1"][1], "AND")
    draw_box(d, *N["F2"], "Формирование отчёта по заказам", C_FUNC, C_FUNC_E, icon="func")
    draw_box(d, *N["F3"], "Формирование отчёта по курьерам", C_FUNC, C_FUNC_E, icon="func")
    draw_operator(d, N["AND2"][0], N["AND2"][1], "AND")
    draw_event(d, *N["E2"], "Отчёты сформированы")
    draw_operator(d, N["XORM"][0], N["XORM"][1], "XOR")
    draw_box(d, *N["F4"], "Проверка и согласование отчётов", C_FUNC, C_FUNC_E, icon="func")
    draw_operator(d, N["XOR1"][0], N["XOR1"][1], "XOR")
    draw_event(d, *N["E3a"], "Отчёты согласованы")
    draw_box(d, *N["F5"], "Утверждение и публикация отчётов", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E3"], "Отчёты утверждены")
    draw_event(d, *N["E3b"], "Отчёты требуют доработки")
    draw_box(d, *N["F6"], "Дорабтка отчётов", C_FUNC, C_FUNC_E, icon="func")
    draw_event(d, *N["E4"], "Отчёты доработаны")

    def obox(k, fill, edge, icon=None):
        x, y, w, h, t = O[k]
        draw_box(d, x, y, w, h, t, fill, edge, fsize=13, radius=10, icon=icon)
    obox("is_sabp", C_IS, C_IS_E, "monitor")
    obox("db_orders", C_DB, C_DB_E, "db")
    obox("doc_rep1", C_DOC, C_DOC_E, "doc")
    obox("doc_rep2", C_DOC, C_DOC_E, "doc")
    obox("is_sedo", C_IS, C_IS_E, "monitor")
    obox("perf_mgr", C_PERF, C_PERF_E, "person")
    obox("doc_appr", C_DOC, C_DOC_E, "doc")

    def fx(k): return N[k][0] - N[k][2]/2
    def fxr(k): return N[k][0] + N[k][2]/2
    def fy(k): return N[k][1]
    def ox(k): return O[k][0] + O[k][2]/2
    def oxl(k): return O[k][0] - O[k][2]/2
    def oy(k): return O[k][1]
    link_obj(d, fxr("F1"), fy("F1"), oxl("is_sabp"), oy("is_sabp"))
    link_obj(d, fxr("E1"), fy("E1"), oxl("db_orders"), oy("db_orders"))
    link_obj(d, fx("F2"), fy("F2"), ox("doc_rep1"), oy("doc_rep1"))
    link_obj(d, fxr("F3"), fy("F3"), oxl("doc_rep2"), oy("doc_rep2"))
    link_obj(d, fxr("F4"), fy("F4"), oxl("is_sedo"), oy("is_sedo"))
    link_obj(d, fx("F4"), fy("F4"), ox("perf_mgr"), oy("perf_mgr"))
    link_obj(d, fx("F5"), fy("F5"), ox("doc_appr"), oy("doc_appr"))

    d.text((W//2, H-40), "Стартовое событие — «Наступил период отчётности»; конечное — «Отчёты утверждены». Параллелизм отчётов — AND-ветвление/слияние; доработка — XOR-петля.",
           font=font(14), fill=(90,90,90), anchor="mm")
    img.save(path, dpi=(200, 200))
    print("saved", path)

def overview(path):
    W, H = 1500, 920
    img = Image.new("RGB", (W, H), C_BG)
    d = ImageDraw.Draw(img)
    title_block(d, W, "Общая схема процессов «Служба доставки еды»",
                "Верхний уровень: 4 процесса EPC и их взаимосвязь")
    procs = [
        (750, 230, "EPC-1. Приём заказов", "САБП"),
        (750, 430, "EPC-2. Распределение по курьерам", "САБП + ГИС"),
        (750, 630, "EPC-3. Отслеживание доставки", "ГИС + Трекинг"),
        (750, 830, "EPC-4. Отчётность", "САБП + СЭДО"),
    ]
    for (x, y, t, sub) in procs:
        draw_box(d, x, y, 560, 72, t, C_FUNC, C_FUNC_E, fsize=18, radius=16, icon="func")
    for i in range(3):
        y0 = procs[i][1] + 36
        y1 = procs[i+1][1] - 36
        arrow_v(d, 750, y0, y1)
    # подписи ИС — сбоку от стрелок, чтобы не перекрывать
    d.text((780, 330), "САБП", font=font(13), fill=(90,90,90), anchor="lm")
    d.text((780, 530), "САБП + ГИС", font=font(13), fill=(90,90,90), anchor="lm")
    d.text((780, 730), "ГИС + Трекинг", font=font(13), fill=(90,90,90), anchor="lm")
    d.text((750, 150), "Событие: Клиент оформил заявку", font=font(14, bold=True), fill=C_EVENT_E, anchor="mm")
    # пунктирная связь EPC-3 -> EPC-4 (данные)
    d.line([(1030, 630), (1180, 630), (1180, 830), (1030, 830)], fill=(150,150,150), width=2)
    d.text((1195, 730), "данные о заказах", font=font(13), fill=(120,120,120), anchor="lm")
    img.save(path, dpi=(200, 200))
    print("saved", path)

if __name__ == "__main__":
    os.makedirs("diagrams", exist_ok=True)
    epc1("diagrams/EPC-1_Приём_заказов.png")
    epc2("diagrams/EPC-2_Распределение.png")
    epc3("diagrams/EPC-3_Отслеживание.png")
    epc4("diagrams/EPC-4_Отчётность.png")
    overview("diagrams/Общая_схема.png")
