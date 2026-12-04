# news-image-20261204

A 1024×1024 newspaper front page summing up Friday 4 December 2026's world news as supplied: Hormuz tankers hit, the Sarov nuclear-centre fire, the Papua riots, and the OECD growth forecast. Run `python3 main.py`; it writes `/output/entry.png`, or `output/entry.png` if that directory is unavailable, with `entry.png` in the current directory as a final fallback. The output is deterministic. The drawing uses Pillow (`python3 -m pip install Pillow`) with DejaVu fonts bundled as base64 in `fonts/`. Python 3.13 is supported. If rendering fails, a bundled `entry.png` or `entry.png.b64` is used when available. The program verifies the PNG dimensions and prints its byte size and output path.

The program needs no network access and writes no timestamps into the image, so the output is byte-identical on every run in the same environment.
