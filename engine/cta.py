"""Closing CTA (same choreography as the Shorts skill): phone rises, taps FOLLOW, share sheet, picks a contact, SEND,
paper plane. Start it ~0.75 s after the narrator says "follow karo". Paper-cutout styling for the Hindi channel."""
import math, skia, numpy as np
from core import W, H, clamp, ease_out, ease, typeface, label_text_font

def _p(c, a=255): return skia.Paint(AntiAlias=True, Color=skia.Color(*c, a))

def _finger(c, x, y, press):
    s = 1 - 0.12 * press
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-18)
    sh = _p((0, 0, 0), 70); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34 + 8, -10 + 12, 34 + 8, 260 + 12), 34, 34), sh)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -10, 34, 260), 34, 34), _p((176, 112, 63)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, 0, 22, 44), 16, 16), _p((240, 214, 196)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -10, 34, 260), 34, 34),
                skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(250, 248, 242)))
    c.restore()
    if press > 0.2:
        for k in range(3):
            r = 50 + 40 * k * press
            c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                                                Color=skia.Color(255, 255, 255, int(160 * press * (1 - k / 3)))))

def cta_phone(c, t, t0, scene_img=None, contact="TAPE WALA DOST", screen_gag=None):
    """scene_img: skia.Image of the current frame (shown on the phone screen). screen_gag(c, rect) draws on the screen."""
    u = t - t0
    if u < 0: return
    rise = ease_out(clamp(u / 0.6))
    pw, ph = 500, 1000
    px, py = W / 2 - pw / 2, 640 + (1 - rise) * 1400
    font_b = lambda s: skia.Font(typeface(), s)
    c.save()
    sh = _p((0, 0, 0), 120); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px + 10, py + 26, pw, ph), 64, 64), sh)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 6, py - 6, pw + 12, ph + 12), 68, 68), _p((250, 248, 242)))  # paper cut edge
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px, py, pw, ph), 64, 64), _p((24, 25, 30)))
    scr = skia.Rect.MakeXYWH(px + 18, py + 18, pw - 36, ph - 36)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(scr, 48, 48), True)
    if scene_img is not None:
        c.drawImageRect(scene_img, scr, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    else:
        c.drawRect(scr, _p((43, 53, 80)))
    if screen_gag: screen_gag(c, scr, u)
    # channel row + follow button
    following = u > 1.05
    bx, by = px + 40, py + ph - 170
    c.drawCircle(bx + 34, by + 27, 30, _p((206, 32, 30)))
    label_text_font(c, "K", bx + 34, by + 27, 34, (255, 255, 255))
    fb = skia.Rect.MakeXYWH(bx + 84, by, 200, 56)
    c.drawRRect(skia.RRect.MakeRectXY(fb, 28, 28), _p((90, 95, 107) if following else (206, 32, 30)))
    lab = "FOLLOWING" if following else "FOLLOW"
    f = font_b(28); c.drawString(lab, fb.centerX() - f.measureText(lab) / 2, by + 39, f, _p((255, 255, 255)))
    # share sheet
    if u > 1.9 and u < 4.3:
        k = ease_out(clamp((u - 1.9) / 0.4))
        sy = py + ph - 18 - 470 * k
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px + 18, sy, pw - 36, 500), 36, 36), _p((248, 243, 232), 250))
        f2 = font_b(34); s = "BHEJO"
        c.drawString(s, px + pw / 2 - f2.measureText(s) / 2, sy + 58, f2, _p((30, 30, 34)))
        cols = [(230, 90, 80), (77, 171, 247), (250, 200, 60), (105, 190, 110), (177, 151, 252), (255, 169, 77), (99, 200, 170), (240, 130, 172)]
        for i in range(8):
            cx = px + 100 + (i % 4) * 100; cy = sy + 140 + (i // 4) * 130
            chosen = i == 1 and u > 2.85
            c.drawCircle(cx, cy, 40, _p(cols[i]))
            c.drawCircle(cx, cy - 8, 14, _p((255, 255, 255), 210))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 22, cy + 8, 44, 20), 10, 10), _p((255, 255, 255), 210))
            if chosen:
                c.drawCircle(cx, cy, 46, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=skia.Color(206, 32, 30)))
        if u > 2.85:
            f3 = font_b(24); c.drawString(contact, px + 200 - f3.measureText(contact) / 2, sy + 228, f3, _p((206, 32, 30)))
        sent = u > 3.45
        sb = skia.Rect.MakeXYWH(px + 60, sy + 400, pw - 120, 62)
        c.drawRRect(skia.RRect.MakeRectXY(sb, 31, 31), _p((47, 160, 74) if sent else (206, 32, 30)))
        lab = "SENT" if sent else "SEND"
        f4 = font_b(32); c.drawString(lab, sb.centerX() - f4.measureText(lab) / 2, sb.top() + 44, f4, _p((255, 255, 255)))
    c.restore()
    if u > 3.7:  # paper plane
        k = ease(clamp((u - 3.7) / 0.9))
        x, y = px + pw / 2 + 460 * k, py + 300 - 560 * k
        p = skia.Path(); p.moveTo(x + 46, y); p.lineTo(x - 46, y - 20); p.lineTo(x - 22, y + 4); p.lineTo(x - 38, y + 34); p.close()
        c.drawPath(p, _p((255, 255, 255), int(255 * (1 - 0.6 * k))))
    c.restore()
    if u < 4.4:
        if u < 1.2:   tx, ty, pr = bx + 184, by + 28, clamp(1 - abs(u - 1.0) / 0.15)
        elif u < 2.6: tx, ty, pr = bx + 184 + (u - 1.2) * 40, by + 120 + (u - 1.2) * 60, 0
        elif u < 3.1: tx, ty, pr = px + 200, py + ph - 18 - 470 + 140, clamp(1 - abs(u - 2.85) / 0.15)
        else:         tx, ty, pr = px + pw / 2, py + ph - 18 - 470 + 431, clamp(1 - abs(u - 3.4) / 0.15)
        e = ease_out(clamp(u / 0.9))
        _finger(c, tx + 8, ty - 6 + 930 * (1 - e), pr)
