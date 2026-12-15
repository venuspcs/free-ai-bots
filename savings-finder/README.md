# Savings Finder 1.0.0

Finds deals, coupons, and sales on the categories and items you pick, summarized by a small AI that runs on your computer. Free and open source (GPL-3.0-or-later), by Veteran Prepper.

See the [main README](../README.md#savings-finder) for downloads, install steps, and screenshots.

## What's here
- `savfind/` - the Python source (PyQt6 window, local page server, deal reader, local AI).
- `assets/` - icons.
- `SavingsFinder.nsi` - the Windows installer script (NSIS), with `modern-wizard.bmp`.
- `README.txt` - the short readme shipped with the Windows install.
- `LICENSE.txt` - GPL-3.0. `LICENSE-llama.cpp` - MIT license of the bundled AI engine.

## Run from source
Needs Python 3.13, PyQt6, certifi, and a llama-server from llama.cpp next to the app (or set SAVFIND_LLAMA_SERVER).

    python -m savfind

The deals page is at http://127.0.0.1:8782/.

## Build the Windows installer
On Windows with NSIS installed, put the embedded Python, llama-server, the app, and assets into a `tree` folder, then run `makensis SavingsFinder.nsi`.
