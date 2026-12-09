"""Scheda grafica della Rassegna AI SBD (1080x1350, 4:5; cresce fino a 1920 se serve).

Uso:  python build_card_ai.py dati_ai.json scheda.png
Dati: {"data": "Mercoledì 9 dicembre 2026",
       "notizie": [{"tipo": "DA PROVARE|DA INSEGNARE|DA SAPERE|ATTENZIONE",
                    "titolo": "...", "per_noi": "..."}],          # max 5
       "da_provare": "..."}                                       # opzionale, 1-3 righe

Stesso sistema della scheda energia (build_card.py): palette SBD chiusa, Aspekta 350/500/550,
testata antracite, margine 64 px. Niente lime (è il filo del settore energia).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
from build_card import F, wrap, PAPER, PAPER_L, INK, ANTR, INK52, W, M, HERE

TF, BF, GAP = 32, 24, 16
NEWS_TOP = 262


def layout(dr, n):
    tl = wrap(dr, n["titolo"], F(550, TF), W - 2 * M - 64, 2)
    bl = wrap(dr, n["per_noi"], F(350, BF), W - 2 * M - 64, 3)
    return tl, bl, 28 + 34 + 12 + len(tl) * 40 + 6 + len(bl) * 32 + 24


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    news = d["notizie"][:5]
    probe = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    dp = wrap(probe, d["da_provare"], F(350, BF), W - 2 * M - 64, 4) if d.get("da_provare") else []
    dp_h = (28 + 34 + 12 + len(dp) * 32 + 24) if dp else 0
    need = NEWS_TOP + sum(layout(probe, n)[2] + GAP for n in news) + dp_h + GAP + 96
    H = max(1350, min(1920, need))
    im = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(im)

    dr.rectangle([0, 0, W, 220], fill=ANTR)
    logo = Image.open(os.path.join(HERE, "assets", "logo_white.png")).convert("RGBA")
    lw = 330; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, (M, 56), logo)
    dr.text((M, 110), "RASSEGNA AI", font=F(550, 54), fill="white")
    dr.text((M, 174), d["data"], font=F(350, 26), fill="#D9D8C8")
    dr.rectangle([0, 220, W, 226], fill=INK52)

    y = NEWS_TOP
    for n in news:
        tl, bl, h = layout(dr, n)
        dr.rounded_rectangle([M, y, W - M, y + h], radius=18, fill="white")
        dr.rectangle([M, y + 18, M + 6, y + h - 18], fill=ANTR)
        chip = n.get("tipo", "DA SAPERE").upper()
        cf = F(500, 20); cw = dr.textlength(chip, font=cf) + 28
        filled = chip.startswith("ATTENZ")
        dr.rounded_rectangle([M + 32, y + 26, M + 32 + cw, y + 60], radius=17,
                             fill=ANTR if filled else None, outline=ANTR, width=2)
        dr.text((M + 46, y + 31), chip, font=cf, fill="white" if filled else ANTR)
        yy = y + 74
        for l in tl:
            dr.text((M + 32, yy), l, font=F(550, TF), fill=ANTR); yy += 40
        yy += 6
        for l in bl:
            dr.text((M + 32, yy), l, font=F(350, BF), fill=INK); yy += 32
        y += h + GAP

    if dp:  # riquadro "Da provare questa settimana", su fondo antracite
        dr.rounded_rectangle([M, y, W - M, y + dp_h], radius=18, fill=ANTR)
        dr.text((M + 32, y + 28), "DA PROVARE QUESTA SETTIMANA", font=F(500, 22), fill="#D9D8C8")
        yy = y + 74
        for l in dp:
            dr.text((M + 32, yy), l, font=F(350, BF), fill="white"); yy += 32
        y += dp_h + GAP

    dr.line([M, H - 74, W - M, H - 74], fill=INK52, width=2)
    dr.text((M, H - 58), "Fonti e link nella mail", font=F(350, 22), fill=INK)
    t = "smartbuildingdesign.it"
    dr.text((W - M - dr.textlength(t, font=F(500, 22)), H - 58), t, font=F(500, 22), fill=ANTR)
    if y > H - 90:
        print("ATTENZIONE: notizie oltre il piede, asciugare i testi", file=sys.stderr)
    im.save(out, optimize=True)
    print("ok", out, "fine contenuti a y =", y)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
