"""Scheda grafica della Rassegna energia SBD (1080x1350, 4:5, pronta per WhatsApp).

Uso:  python build_card.py dati.json scheda.png
Dati: {"data": "Venerdì 27 novembre 2026",
       "pun": {"oggi": 277.41, "ieri": 258.16, "giorno": "26/11", "fonte": "GME via Segugio",
               "storico": [[ "20/11", 241.0 ], ...]},          # opzionale, per la linea
       "notizie": [{"tipo": "OPPORTUNITÀ|OBBLIGO|DA SAPERE", "titolo": "...",
                    "per_noi": "...", "scadenza": "..."}]}      # max 4

Palette SBD chiusa; unit Maintenance & Energy Management (antracite). Font Aspekta 350/500/550.
Tutte le misure sono in px sulla tela 1080x1350; margine laterale 64 px (~6% come i template social).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, "assets", "fonts", f"Aspekta-{w}.ttf"), s)

PAPER, PAPER_L = "#ECEBD9", "#F3F2E6"
INK, ANTR, LIME = "#5B5558", "#383E43", "#9ABA2F"   # lime solo come filo sottile del nostro settore energia
INK52 = "#A3A08F"
W, H, M = 1080, 1350, 64


def wrap(draw, text, font, maxw, maxlines):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    if len(lines) > maxlines:  # taglio dichiarato: il testo va asciugato a monte
        lines = lines[:maxlines]
        while draw.textlength(lines[-1] + "…", font=font) > maxw:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] += "…"
    return lines


def eur(x, dec=2):
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


TF, BF = 32, 24          # titolo / "per noi": corpi tarati per 5 notizie
NEWS_TOP = 262 + 252     # inizio blocco notizie (sotto la scheda PUN)
GAP = 16


def layout(dr, n):
    tl = wrap(dr, n["titolo"], F(550, TF), W - 2 * M - 64, 2)
    bl = wrap(dr, n["per_noi"], F(350, BF), W - 2 * M - 64, 2)
    h = 28 + 34 + 12 + len(tl) * 40 + 6 + len(bl) * 32 + 24
    return tl, bl, h


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    news = d["notizie"][:5]
    # altezza tela: 1350 (4:5) se basta, altrimenti cresce fino a 1920 (9:16, schermo del telefono)
    probe = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    need = NEWS_TOP + sum(layout(probe, n)[2] + GAP for n in news) + 96
    global H
    H = max(1350, min(1920, need))
    im = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(im)

    # --- testata antracite (220 px) con logo bianco e data
    dr.rectangle([0, 0, W, 220], fill=ANTR)
    logo = Image.open(os.path.join(HERE, "assets", "logo_white.png")).convert("RGBA")
    lw = 330; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (M, 56), logo)
    dr.text((M, 110), "RASSEGNA ENERGIA", font=F(550, 54), fill="white")
    dr.text((M, 174), d["data"], font=F(350, 26), fill="#D9D8C8")
    dr.rectangle([0, 220, W, 226], fill=LIME)  # filo del settore energia

    # --- PUN
    p = d["pun"]; y0 = 262
    dr.rounded_rectangle([M, y0, W - M, y0 + 220], radius=18, fill=PAPER_L)
    dr.text((M + 32, y0 + 28), f"PUN · {p.get('giorno', 'oggi')}", font=F(500, 26), fill=INK)
    dr.text((M + 32, y0 + 64), f"{eur(p['oggi'])} €/MWh", font=F(550, 74), fill=ANTR)
    dr.text((M + 32, y0 + 160), f"{eur(p['oggi'] / 1000, 3)} €/kWh · {p.get('fonte', 'GME')}", font=F(350, 24), fill=INK)
    if p.get("ieri"):
        dv = (p["oggi"] - p["ieri"]) / p["ieri"] * 100
        arrow = "▲" if dv > 0 else ("▼" if dv < 0 else "=")
        tx = f"{arrow} {eur(abs(dv), 1)}%"
        fnt = F(550, 44)
        tw = dr.textlength(tx, font=fnt)
        dr.text((W - M - 32 - tw, y0 + 40), tx, font=fnt, fill=ANTR)
        sub = f"ieri {eur(p['ieri'])}"
        dr.text((W - M - 32 - dr.textlength(sub, font=F(350, 24)), y0 + 98), sub, font=F(350, 24), fill=INK)
    st = p.get("storico") or []
    if len(st) >= 3:  # linea degli ultimi giorni, nell'angolo basso a destra
        vals = [v for _, v in st]; lo, hi = min(vals), max(vals); rng = (hi - lo) or 1
        x0, x1, yb, yt = W - M - 330, W - M - 32, y0 + 196, y0 + 140
        pts = [(x0 + i * (x1 - x0) / (len(vals) - 1), yb - (v - lo) / rng * (yb - yt)) for i, v in enumerate(vals)]
        dr.line(pts, fill=ANTR, width=4, joint="curve")
        dr.ellipse([pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7], fill=LIME)

    # --- notizie (max 4), altezza adattiva
    y = NEWS_TOP
    gap = GAP
    for n in news:
        tf, bf = F(550, TF), F(350, BF)
        tl, bl, h = layout(dr, n)
        dr.rounded_rectangle([M, y, W - M, y + h], radius=18, fill="white")
        dr.rectangle([M, y + 18, M + 6, y + h - 18], fill=ANTR)
        # chip tipo
        chip = n.get("tipo", "DA SAPERE").upper()
        cf = F(500, 20); cw = dr.textlength(chip, font=cf) + 28
        filled = chip.startswith("OBBLIG")
        dr.rounded_rectangle([M + 32, y + 26, M + 32 + cw, y + 60], radius=17,
                             fill=ANTR if filled else None, outline=ANTR, width=2)
        dr.text((M + 46, y + 31), chip, font=cf, fill="white" if filled else ANTR)
        if n.get("scadenza"):
            sc = n["scadenza"]; sf = F(500, 22)  # niente simboli: Aspekta non ha il glifo orologio
            dr.text((W - M - 32 - dr.textlength(sc, font=sf), y + 31), sc, font=sf, fill=ANTR)
        yy = y + 74
        for l in tl:
            dr.text((M + 32, yy), l, font=tf, fill=ANTR); yy += 40
        yy += 6
        for l in bl:
            dr.text((M + 32, yy), l, font=bf, fill=INK); yy += 32
        y += h + gap

    # --- piede
    dr.line([M, H - 74, W - M, H - 74], fill=INK52, width=2)
    dr.text((M, H - 58), "Fonti e link nella mail", font=F(350, 22), fill=INK)
    t = "smartbuildingdesign.it"
    dr.text((W - M - dr.textlength(t, font=F(500, 22)), H - 58), t, font=F(500, 22), fill=ANTR)
    if y > H - 90:
        print("ATTENZIONE: notizie oltre il piede, asciugare i testi", file=sys.stderr)
    im.save(out, optimize=True)
    print("ok", out, "fine notizie a y =", y)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
