# AgroTV — winter promo (Târgul de Crăciun 2026)

Holiday promos for AgroTV Moldova, built from the Christmas market footage (Chișinău, 08.12.2026, reporter Felicia Nicolaescu) plus original 2D motion graphics and synthesized music.

The videos are in the [Releases](../../releases) section.

## v2: cinematic Christmas (latest)

Evergreen, burgundy and gold, with Playfair Display titles, light leaks, film grain and an original score. Rendered by `promo2.py`.

| Version | Length | Format | Loudness |
|---|---|---|---|
| `AGROTV_CRACIUN_v2_ORIZONTAL_16x9.mp4` | 30 s | 1920×1080, 50 fps | −22.1 LUFS (TV) |
| `AGROTV_CRACIUN_v2_VERTICAL_9x16.mp4` | 20 s | 1080×1920, 50 fps | −12.9 LUFS (social) |

![v2 sheet](preview/v2_sheet_16x9.jpg)

`promo2.py H|V [sheet]` also needs Playfair Display (OFL, not included) in `D:/agro-work/felicia/09_WORK/fonts`.

## v1: advent calendar

| Version | Length | Format | Loudness |
|---|---|---|---|
| `AGROTV_IARNA_ORIZONTAL_16x9.mp4` | 30 s | 1920×1080, 50 fps | −22.3 LUFS (TV) |
| `AGROTV_IARNA_VERTICAL_9x16.mp4` | 20 s | 1080×1920, 50 fps | −13.9 LUFS (social) |

### Structure
1. **Ornament intro.** A magenta-to-teal ornament drops over 2D snow: *"Magia sărbătorilor / a ajuns în Chișinău"*. The ornament then irises open to the market lights.
2. **Advent calendar.** The shot shrinks into a grid of "Decembrie" doors that swing open onto clips.
3. **Door zoom.** Door 24 (Santa's house) zooms to full screen.
4. **Montage.** Cut on the beat, with candy-stripe, ornament-iris and shutter wipes. Pill captions in the "TV MOLDOVA" style.
5. **End card.** A gift tag carrying the AgroTV logo: *"Sărbători fericite! / Crăciun fericit și un An Nou îmbelșugat!"*.

![sheet](preview/sheet_16x9.jpg)
![end](preview/end_16x9.jpg)

### Rendering
`promo.py H|V [sheet]` runs on the render PC. It expects the footage in `D:/agro-work/felicia/02_FOOTAGE/targ` and Poppins in `C:/Windows/Fonts`. It extracts graded clip caches, synthesizes the music, then renders frames in parallel (`PROMO_WORKERS`, default 12) to libx264.

Brand colours: aubergine `#1B1030`, magenta `#8F1766`, teal `#009099` / `#2BB3B1`, cream `#F7F0E5`. The AgroTV wordmark is rebuilt in Poppins ExtraBold/SemiBold, because no high-res logo file was available.
