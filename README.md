# Ezine reader (static)

Retro DOS/BBS-style web reader for virus-writing & low-level ezines: **29A** (1–8, 4s), **MATRiX** (1–3), **iKX Xine** (1–5), **VLAD** (2–7), **40Hex** (1–14), **NuKE** (5–8), **SLAM** (1, 2, 4), **Insane Reality** (1–8), **Phrack** (1–60), **rRlf** (1–7), **EOF** (1–3), **Valhalla** (1–4) and **tmp.0ut** (1–5). 100% static, EN/FR UI, read-only: nothing is ever executed.

**Live demo:** https://petikvx.github.io/ezine-reader/

## Layout
    index.html, css/, js/   the reader
    data/                   catalog + search index (generated)
    raw/29a/29a-*           29A issues, served as-is (decoded as CP437 in the browser)
    raw/MATRiX/mtx*         MATRiX issues
    raw/tmpout/1..5         tmp.0ut volumes
    raw/xine/xine-*         iKX Xine issues
    raw/vlad/vlad-*         VLAD issues
    raw/40hex/40hex-*       40Hex issues
    raw/phrack/             Phrack issues 1–60
    raw/rrlf/rrlf*          rRlf issues 1–7
    raw/eof/eof*            EOF issues 1–3
    raw/valhalla/valhalla*  Valhalla issues 1–4
    tools/build.py          regenerates data/
    serve.sh                local server

For safety this repository ships **text, source code and images only**: executables (`.exe`, `.com`, `.dll`, …) and archives (`.zip`, `.rar`, …) from the original releases are not included.

## Run locally
    ./serve.sh [port]                       # serves on http://localhost:8000 and opens the browser
    python3 tools/build.py [raw_dir] data   # optional: rebuild catalog + search index (Python 3 only)

`raw_dir` is a folder containing `29a/`, `MATRiX/`, `xine/`, `vlad/`, `40hex/`, `phrack/`, `rrlf/`, `eof/`, `valhalla/` and `tmpout/` (default: `raw/`). The site is fully static, so it can be hosted as-is (e.g. GitHub Pages).

## Keys
`/` search · `[` `]` previous/next article · `Esc` back · `j`/`k` scroll. Buttons: font size, theme (vga/green/amber/blue), CRT effect, FR/EN.

## Font
Uses `Perfect DOS VGA 437` / `Px437 IBM VGA` if installed, else DejaVu Sans Mono. To bundle one, add an `@font-face` in `css/style.css`.

## Credits
Ezine contents belong to their original authors (29A, MATRiX, iKX, VLAD, PHALCON/SKISM, Phrack Inc., rRlf, EOF, Valhalla, tmp.0ut).
