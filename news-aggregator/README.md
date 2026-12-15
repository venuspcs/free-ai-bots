# News Aggregator 1.0.1

Your news, your topics, sorted and summarized by a small AI that runs on your computer. Free and open source (GPL-3.0-or-later), by Veteran Prepper.

See the [main README](../README.md#news-aggregator) for downloads, install steps, and screenshots.

## What's here
- `newsagg/` - the Python source (PyQt6 window, local page server, feed reader, local AI).
- `assets/` - icons.
- `NewsAggregator.nsi` - the Windows installer script (NSIS), with `icon.ico` and `modern-wizard.bmp`.
- `LICENSE.txt` - GPL-3.0. `LICENSE-llama.cpp` - MIT license of the bundled AI engine.

## Run from source
Needs Python 3.13, PyQt6, certifi, and a llama-server from llama.cpp next to the app (or set NEWSAGG_LLAMA_SERVER).

    python -m newsagg

The news page is at http://127.0.0.1:8781/.

## Build the Windows installer
On Windows with NSIS installed, put the embedded Python, llama-server, the app, and assets into a `tree` folder, then run `makensis NewsAggregator.nsi`.
