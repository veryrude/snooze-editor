<div align="center">

<img src="ui/art/icon.png" alt="Snooze Editor" width="96" height="96">

# Snooze Editor

**Free, open-source GTA VI story save editor for PS5 (no jailbreak required)**  
Custom crimson & obsidian edition built on [Save Garage](https://github.com/NotHGM/save-garage) **1.64.0**

![Version](https://img.shields.io/badge/version-1.64.0-dc2626?style=flat-square)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-18181b?style=flat-square)
![License](https://img.shields.io/badge/license-GPL--3.0-b91c1c?style=flat-square)

</div>

---

## Features

- **Money & Economy** — Edit BuckMe Bank, Family Savings, and Lucia & Jason's cash within spendable limits (plus optional experimental stacks).
- **Garage & 3D Car Studio** — Add any of **334 vehicles** (up to 40 per save), Rhino tank, police/emergency looks, custom plates across 94 designs, and apply one plate to all cars at once.
- **Wardrobe & 3D Outfit Editor** — Browse ~**4,873 clothing items**, swimwear, tattoos, makeup, hair, weapon finishes, and saved outfits.
- **Ammo, Guns & Stats** — One-click ammo refill, unlock weapons with default kits, edit **90 named stats**, and track the **100% checklist**.
- **No Jailbreak Required** — Uses your PS5's built-in **Data Transfer** over your local home network. Every original save is backed up before editing.

## Snooze Customizations

- **Crimson & Obsidian Theme** (`ui/snooze-revamp.css`) with custom 5-pointed crimson star logo (`assets/icon.ico`, `ui/art/icon.png`, `ui/art/icon.svg`) and hero banner.
- **Discord Rich Presence** (`engine/discord_rpc.py`) — pure-Python IPC client showing live status (`Editing`, `Downloading`, `Sending`) and elapsed time when running the app.
- **Standalone App Window** on Windows (Edge/Chrome `--app` mode with automatic fallback to your default browser).
- **Performance-Tuned 3D Viewer** — high-performance GPU preference, `1x` drag scaling, adaptive shadow/DPR fallback, and 3D camera presets.
- **Snowflakes Toggle** (`❄ Snowflakes`) with clean header & footer (no Support, VIP, or Join Discord clutter).
- **Apply to All Cars** plate button & active-car error details.

## Quick Start

### Run from source (Windows / macOS / Linux)

```bash
pip install -r requirements.txt
python engine/main.py --open
```

### Build `Snooze.exe` (Windows)

```bat
pip install -r requirements.txt pyinstaller
scripts\build_windows.bat
```

The built executable will be in `build_out\dist\Snooze\Snooze.exe`.

## Website (GitHub Pages)

The landing and download page is included at `docs/index.html`.  
To host it for free on GitHub Pages:

1. Open your GitHub repository **Settings → Pages**.
2. Under **Build and deployment**, select **Deploy from a branch**.
3. Choose branch **`main`** and folder **`/docs`**, then click **Save**.

## Credits & License

- Built on [Save Garage](https://github.com/NotHGM/save-garage) by **NotHGM** and contributors.
- Licensed under the **GNU GPL v3** — see [`LICENSE`](LICENSE), [`NOTICE`](NOTICE), and [`CREDITS.md`](CREDITS.md).
- GTA VI artwork © Rockstar Games. Snooze Editor is a fan-made tool and is not affiliated with, approved, or endorsed by Rockstar Games, Take-Two Interactive, or Sony Interactive Entertainment.
