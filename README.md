# sbd-rassegna

Scheda grafica della **Rassegna energia** di Smart Building Design (uso interno).

```
pip install -r requirements.txt
python build_card.py dati.json scheda.png
```

- `build_card.py`: disegna la scheda (1080 px di larghezza, altezza da 1350 a 1920 px secondo il numero di notizie, max 5).
- `esempio.json`: formato dei dati.
- `assets/`: font Aspekta (350/500/550) e logo SBD bianco/antracite dal brand kit.

La usa la routine cloud "Rassegna energia SBD (per Agostino)".
