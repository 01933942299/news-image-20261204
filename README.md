# The World Today — 4 December 2026 in one image

A program that draws a newspaper front page summing up Friday
4 December 2026's world news in a single 1024×1024 image.

## The four stories

1. **Middle East — Tankers hit in the Strait of Hormuz.** Three tankers
   struck by mines since Thursday night as the crisis deepens; Houthi
   missiles hit a Saudi base, killing Syria's navy chief.
   (Sources: Gulf News, WION, Just Security)
2. **Russia — Fire at nuclear centre kills 5.** Five dead after a fire at
   Russia's main nuclear research centre in Sarov; officials say radiation
   levels are normal. (Sources: The Hindu, Just Security)
3. **Indonesia — Papua riots kill 64.** Two days of riots linked to Papua's
   independence push leave 64 dead and thousands displaced.
   (Source: The Hindu)
4. **World economy — OECD lifts growth forecast to 3.2%.** The OECD raises
   its 2026 world growth forecast from 2.9%. (Source: Gulf News)

## How to run

```sh
python3 main.py
```

Writes `/output/entry.png` (falls back to `./output/entry.png` if
`/output` is not writable). No network, no randomness, no timestamps —
running it twice produces identical bytes. Requires Python 3.13 and
Pillow; if Pillow is unavailable it copies the bundled `entry.png`
(the same image) instead. Fonts in `fonts/` are DejaVu (public domain
style free fonts) so rendering is identical everywhere.

## Files

- `main.py` — the program that draws the image
- `entry.png` — the rendered image (also the Pillow-free fallback)
- `fonts/` — bundled DejaVu fonts used by the renderer
- `LICENSE` — MIT

Built for the make.fun bounty "Sum up 4 December's world news in one image".
