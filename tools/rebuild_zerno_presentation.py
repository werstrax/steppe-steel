# -*- coding: utf-8 -*-
"""
Презентация «Ангар для хранения зерна нового поколения» (clean_zerno (4).pdf, 12 слайдов):
слайды — сплошные картинки 2560×1440 с впечатанным текстом. Рендеры зданий заменяются
реальными кадрами съёмки с дрона 24.09.2026; текст, иконки и схемы остаются как есть.
На слайде 12 впечатанный старый номер заменяется актуальным (см. PHONE_*).
Координаты — в пикселях слайда 2560×1440.
Куда писать результат, можно задать переменной окружения ZERNO_OUT_PDF (по умолчанию — рядом со скриптом).
"""
import glob, os
import fitz
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_PDF = r"C:\Users\Flockyman\Downloads\clean_zerno (4).pdf"
OUT_PDF = os.environ.get("ZERNO_OUT_PDF") or os.path.join(HERE, "steppe-steel-zernohranilishcha.pdf")
DRONE = sorted(glob.glob(r"C:/Users/Flockyman/Desktop/stepee steel site/src/assets/img/raw/drone-2026-09-24/foto/*.JPG"))
ORANGE = (240, 122, 30)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 30)


def photo(n, w, h, ax=0.5, ay=0.5):
    """Кадр №n съёмки, обрезанный под w×h с точкой кадрирования (ax, ay)."""
    im = Image.open(DRONE[n - 1]).convert("RGB")
    W, H = im.size
    ar = w / h
    if W / H > ar:
        nw = round(H * ar); x0 = round((W - nw) * ax); im = im.crop((x0, 0, x0 + nw, H))
    else:
        nh = round(W / ar); y0 = round((H - nh) * ay); im = im.crop((0, y0, W, y0 + nh))
    return im.resize((w, h), Image.LANCZOS)


def bg_color(slide, box):
    """Медианный цвет фона по кольцу вокруг box — для заливки места старого рендера."""
    x0, y0, x1, y1 = box
    px = []
    for x in range(max(0, x0 - 20), min(slide.width, x1 + 20), 7):
        for y in (max(0, y0 - 12), min(slide.height - 1, y1 + 12)):
            px.append(slide.getpixel((x, y)))
    px.sort(key=sum)
    return px[len(px) // 2]


def fill(slide, box, color=None, feather=14):
    color = color or bg_color(slide, box)
    m = Image.new("L", slide.size, 0)
    ImageDraw.Draw(m).rectangle(box, fill=255)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
        ImageDraw.Draw(m).rectangle((box[0] + feather, box[1] + feather, box[2] - feather, box[3] - feather), fill=255)
    slide.paste(Image.new("RGB", slide.size, color), (0, 0), m)


def panel(slide, box, n, ax=0.5, ay=0.5, radius=26, border=None, caption="Объект STEPPESTEEL · 2026"):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    im = photo(n, w, h, ax, ay)
    # мягкая тень
    sh = Image.new("L", slide.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), radius, fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    slide.paste(Image.new("RGB", slide.size, (20, 26, 32)), (0, 0), sh)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    slide.paste(im, (x0, y0), mask)
    d = ImageDraw.Draw(slide)
    if border:
        d.rounded_rectangle(box, radius, outline=border, width=5)
    if caption:
        tw = d.textlength(caption, font=FONT)
        cx, cy = x0 + 22, y1 - 22 - 48
        chip = Image.new("RGBA", (int(tw) + 36, 48), (16, 25, 31, 200))
        slide.paste(chip, (cx, cy), chip)
        d.rectangle((cx, cy, cx + 5, cy + 47), fill=ORANGE)
        d.text((cx + 20, cy + 5), caption, font=FONT, fill=(255, 255, 255))


def bleed_right(slide, x0, n, ax=0.5, ay=0.5, fade=180, caption="Объект STEPPESTEEL · 2026"):
    """Фото до правого края слайда с плавным переходом слева."""
    w, h = slide.width - x0, slide.height
    im = photo(n, w, h, ax, ay)
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    for i in range(fade):
        md.line([(i, 0), (i, h)], fill=int(255 * (i / fade) ** 1.3))
    slide.paste(im, (x0, 0), mask)
    if caption:
        d = ImageDraw.Draw(slide)
        tw = d.textlength(caption, font=FONT)
        cx, cy = slide.width - int(tw) - 36 - 40, h - 48 - 40
        chip = Image.new("RGBA", (int(tw) + 36, 48), (16, 25, 31, 200))
        slide.paste(chip, (cx, cy), chip)
        d.rectangle((cx, cy, cx + 5, cy + 47), fill=ORANGE)
        d.text((cx + 20, cy + 5), caption, font=FONT, fill=(255, 255, 255))


def s01(s):  # титул: синий рендер справа → реальное хранилище с дрона
    # заголовок «…зерна» заканчивается на x≈1360 (y 150–370), карточки — на x≈915;
    # рендер наверху начинается правее x≈1410, внизу — от x≈900
    x0 = 900
    w, h = s.width - x0, s.height
    im = photo(36, w, h, ax=0.5, ay=0.55)
    mask = Image.new("L", (w, h), 0)
    px = mask.load()
    for y in range(h):
        t = min(1, max(0, (y - 400) / 220))            # 0 наверху, 1 ниже y=620
        start = (1400 - x0) * (1 - t) + (1000 - x0) * t  # где начинается переход
        for x in range(w):
            k = (x - start) / 170
            px[x, y] = 0 if k <= 0 else 255 if k >= 1 else int(255 * k ** 1.2)
    s.paste(im, (x0, 0), mask)
    d = ImageDraw.Draw(s)
    cap = "Объект STEPPESTEEL · 2026"
    tw = d.textlength(cap, font=FONT)
    cx, cy = s.width - int(tw) - 36 - 40, h - 48 - 40
    chip = Image.new("RGBA", (int(tw) + 36, 48), (16, 25, 31, 200))
    s.paste(chip, (cx, cy), chip)
    d.rectangle((cx, cy, cx + 5, cy + 47), fill=ORANGE)
    d.text((cx + 20, cy + 5), cap, font=FONT, fill=(255, 255, 255))


def s06(s):  # «Быстрая поставка»: рендер каркаса сверху справа → каркас на объекте
    c = bg_color(s, (1100, 0, 2560, 660))
    fill(s, (1100, 0, 2560, 662), c)
    fill(s, (1600, 0, 2560, 772), c)
    fill(s, (2440, 700, 2560, 1120), c, feather=6)
    fill(s, (1550, 640, 1610, 780), c, feather=6)
    fill(s, (1760, 730, 2095, 905), c, feather=8)
    panel(s, (1180, 50, 2500, 640), 67, ax=0.5, ay=0.55, caption="Каркас на объекте · 2026")


def s08(s):  # «Надёжность конструкции»: рендер узла → реальные фермы каркаса
    c = bg_color(s, (820, 0, 2560, 798))
    fill(s, (820, 0, 2560, 798), c)
    fill(s, (560, 380, 820, 798), c)
    panel(s, (880, 40, 2460, 770), 18, ax=0.5, ay=0.35, caption="Фермы каркаса STEPPESTEEL · 2026")


def s10(s):  # «Инвестиции, которые не теряются»: рендер узла → болтовая сборка на объекте
    c = bg_color(s, (1230, 0, 2560, 1440))
    fill(s, (1230, 0, 2560, 1440), c)
    fill(s, (1168, 990, 1230, 1440), c)
    panel(s, (1300, 60, 2500, 1380), 11, ax=0.45, ay=0.5, caption="Болтовая сборка на объекте · 2026")


def s11(s):  # «Продумано до миллиметра»: коллаж рендеров → три кадра объекта
    c = bg_color(s, (0, 520, 2560, 1440))
    fill(s, (0, 520, 2560, 1440), c)
    fill(s, (1480, 0, 2560, 520), c)
    fill(s, (780, 340, 1500, 540), c)
    panel(s, (110, 560, 1440, 1360), 36, ax=0.5, ay=0.55, border=ORANGE)
    panel(s, (1560, 90, 2460, 700), 67, ax=0.55, ay=0.5, border=ORANGE, caption="Каркас · 2026")
    panel(s, (1560, 780, 2460, 1360), 37, ax=0.5, ay=0.5, border=ORANGE, caption="Зерно под фермами · 2026")


# --- Номер на слайде 12 («Контакты:» справа внизу) ---------------------------------------------
# В исходнике впечатан старый номер «+7 776 603 1766» (конец последней цифры был под серой плашкой,
# которой закрыт водяной знак). Актуальный номер для звонков и WhatsApp — PHONE_NEW.
# Шрифт подобран по глифам оригинала: Inter (шрифт сайта) ~wght 720, сжатие по ширине 0.90, размытие 1.5 px;
# высота цифр, левый край «+» и низ «7» — как у старого номера; просвет между группами ~25 px, как в оригинале.
PHONE_NEW = "+7 775 991 21 04"
PHONE_FONT = os.path.join(HERE, "..", "src", "assets", "fonts", "inter-latin.woff2")
PHONE_X, PHONE_BASE, PHONE_CAP = 1787, 1394, 63  # левый край «+», низ «7», высота «7» (px, порог 50 %)
PHONE_INK = (22, 24, 40)                         # тёмно-синий цвет цифр оригинала
PHONE_WGHT, PHONE_HSCALE, PHONE_BLUR = 720, 0.90, 1.5
PHONE_SPACE_GAP = 23                             # просвет между группами до размытия (после — ~25 px)
PHONE_ERASE = [(1776, 1312, 2446, 1404),         # старый номер вместе с JPEG-ореолом над цифрами
               (2326, 1360, 2560, 1427)]         # серая плашка с ореолом: иначе перекрыла бы «04»
PHONE_RING = [(1745, 1300, 2560, 1308), (1745, 1308, 1773, 1427), (1745, 1420, 2322, 1427), (2450, 1328, 2560, 1356)]
SS = 4                                           # суперсэмплинг при отрисовке цифр


def _phone_font(size):
    f = ImageFont.truetype(PHONE_FONT, size)
    f.set_variation_by_axes([PHONE_WGHT])
    return f


def _phone_glyphs(text):
    """Глифы ×SS (сжатые по ширине) с позициями: внутри группы — шаг шрифта, между группами — PHONE_SPACE_GAP."""
    lo, hi = 40 * SS, 140 * SS          # кегль, при котором высота «7» = PHONE_CAP
    for _ in range(24):
        m = (lo + hi) / 2
        t, b = _phone_font(m).getbbox("7", anchor="ls")[1::2]
        lo, hi = (m, hi) if (b - t) / SS < PHONE_CAP else (lo, m)
    f = _phone_font(hi)
    w, h, base = int(f.size * 1.4), int(f.size * 1.6), int(f.size * 1.2)
    items, ink_right, pen, after_space = [], None, 0.0, False
    for ch in text:
        if ch == " ":
            after_space = True
            continue
        im = Image.new("L", (w, h), 0)
        ImageDraw.Draw(im).text((0, base), ch, font=f, fill=255, anchor="ls")
        im = im.resize((round(w * PHONE_HSCALE), h), Image.LANCZOS)
        l, _, r, _ = im.getbbox()
        ox = -l if ink_right is None else ink_right + PHONE_SPACE_GAP * SS - l if after_space else pen
        items.append((im, ox))
        ink_right, pen, after_space = ox + r, ox + f.getlength(ch) * PHONE_HSCALE, False
    return items, ink_right


def phone_coverage(text):
    """Маска покрытия строки (0..1) в масштабе слайда + сдвиг, совмещающий её с местом старого номера."""
    items, right = _phone_glyphs(text)
    pad = 8 * SS
    W = ((int(right) + 2 * pad) // SS + 1) * SS
    H = (items[0][0].height // SS) * SS
    canvas = Image.new("L", (W, H), 0)
    for im, ox in items:
        layer = Image.new("L", (W, H), 0)
        layer.paste(im, (int(round(ox)) + pad, 0))
        canvas = ImageChops.lighter(canvas, layer)
    small = canvas.crop((0, 0, W, H)).resize((W // SS, H // SS), Image.BOX).filter(ImageFilter.GaussianBlur(PHONE_BLUR))
    c = np.asarray(small).astype(float) / 255
    on = c >= 0.5
    cols = np.where(on.any(0))[0]
    gaps = np.where(np.diff(cols) > 15)[0]
    g1 = cols[: gaps[0] + 1] if len(gaps) else cols          # первая группа «+7»: по ней — низ «7»
    rows = np.where(on[:, g1.min():g1.max() + 1].any(1))[0]
    return c, PHONE_X - int(cols.min()), PHONE_BASE - int(rows.max())


def replace_phone(s, text=PHONE_NEW):
    W, H = s.size
    a = np.asarray(s).astype(float)
    # 1) фон: плоскость по чистому кольцу вокруг номера (фон почти ровный, ~243) + лёгкий шум
    pts, vals = [], []
    for x0, y0, x1, y1 in PHONE_RING:
        sub = a[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1]
        ok = sub.mean(2) >= 236
        pts.append(np.stack([np.ones(ok.sum()), xx[ok], yy[ok]], 1))
        vals.append(sub[ok])
    coef = np.linalg.lstsq(np.concatenate(pts), np.concatenate(vals), rcond=None)[0]
    m = Image.new("L", s.size, 0)
    for x0, y0, x1, y1 in PHONE_ERASE:
        ImageDraw.Draw(m).rectangle((x0, y0, x1 - 1, y1 - 1), fill=255)
    mk = np.asarray(m.filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., None] / 255
    Y0, X0 = 1290, 1740                                       # всё, что меняется, лежит правее/ниже
    yy, xx = np.mgrid[Y0:H, X0:W]
    plane = coef[0] + xx[..., None] * coef[1] + yy[..., None] * coef[2]
    plane += np.random.default_rng(1766).normal(0, 0.6, (H - Y0, W - X0))[..., None]
    out = a.copy()
    out[Y0:, X0:] = a[Y0:, X0:] * (1 - mk[Y0:, X0:]) + plane * mk[Y0:, X0:]
    # 2) новый номер
    c, ox, oy = phone_coverage(text)
    h, w = c.shape
    reg = out[oy:oy + h, ox:ox + w]
    reg[:] = reg * (1 - c[..., None]) + np.array(PHONE_INK, float) * c[..., None]
    res = Image.fromarray(np.clip(out + 0.5, 0, 255).astype("uint8"))
    # лёгкая «резкость» с ореолом, как у впечатанного текста оригинала
    box = (PHONE_ERASE[0][0], PHONE_ERASE[0][1], min(W, ox + w + 4), PHONE_ERASE[0][3] + 2)
    res.paste(res.crop(box).filter(ImageFilter.UnsharpMask(radius=2, percent=35, threshold=0)), box[:2])
    x0, y0 = min(X0, ox), min(Y0, oy)
    s.paste(res.crop((x0, y0, W, H)), (x0, y0))


def s12(s):  # «Почему это выгоднее»: синий рендер слева → готовое хранилище с дрона; актуальный номер
    c = bg_color(s, (0, 250, 1470, 1400))
    fill(s, (0, 250, 1470, 1400), c)
    panel(s, (60, 300, 1400, 1340), 33, ax=0.55, ay=0.5)
    replace_phone(s)


EDITS = {1: s01, 6: s06, 8: s08, 10: s10, 11: s11, 12: s12}

src = fitz.open(SRC_PDF)
out = fitz.open()
for pno, page in enumerate(src, start=1):
    xref = [i[0] for i in page.get_images(full=True) if page.get_image_rects(i[0])][0]
    pix = fitz.Pixmap(src, xref)
    if pix.n > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    slide = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if pno in EDITS:
        EDITS[pno](slide)
    jpg = os.path.join(os.path.dirname(OUT_PDF), f"new-s{pno:02d}.jpg")
    slide.save(jpg, quality=88, optimize=True, progressive=True)
    p = out.new_page(width=page.rect.width, height=page.rect.height)
    p.insert_image(p.rect, filename=jpg)
out.set_metadata({"title": "STEPPESTEEL — зернохранилище нового поколения", "author": "STEPPESTEEL", "subject": "Напольное зернохранилище на стальном каркасе завода"})
out.save(OUT_PDF, garbage=4, deflate=True)
print("готово:", OUT_PDF, round(os.path.getsize(OUT_PDF) / 1e6, 1), "МБ,", out.page_count, "стр.")
