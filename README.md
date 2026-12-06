# Donkey Kong Bananza PC Recompilation — Low-End PC & Integrated GPU (No Dedicated GPU Required)

🌐 **Languages**: **English** | [Français (README.fr.md)](README.fr.md)

<a href="https://recomplauncher.com/game/donkey-kong-bananza-pc-lowspec"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a> <a href="https://discord.gg/7nsSFYXFt4"><img alt="Join Discord" src="https://img.shields.io/badge/Discord-Join%20Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" height="48"></a>

An optimized, beginner-friendly, **one-click Windows installer & 3-second fast updater** for the native PC static recompilation port of **Donkey Kong Bananza** (`dkb-pc-recomp`).  
Delivering smooth **1080p 50–60 FPS** gameplay on modest laptops and **integrated graphics (iGPUs) without a dedicated GPU**. Compatible with **RecompLauncher** (`recomplauncher.json` included).

> **Legal Notice**: This repository and its Releases contain **NO copyrighted Nintendo files** (no game code, no ExeFS, no RomFS, no decryption keys). You must provide your own legally dumped copy of the game (`.nup` file or extracted `ExeFS` + `RomFS` folders).

---

## Who is this project for?

This edition is built for players looking for:
- **Donkey Kong Bananza PC recompilation** tuned for performance first.
- **Playing without a dedicated GPU** (no NVIDIA RTX / AMD RX card required).
- **Low-end PC gaming** on thin laptops, budget desktops, and mini-PCs.
- **Intel integrated graphics** (Intel Iris Xe, Intel UHD Graphics).
- **AMD integrated graphics** (AMD Radeon Vega 7, Vega 8, Radeon 680M/780M).
- **Shared GPU memory optimization** (UMA laptop memory tuning).
- **Low VRAM optimization** (4× smaller texture footprint via ASTC→BC3).
- **Vulkan performance optimization** & built-in 2× / **3× Frame Generation**.

> *If you have a powerful dedicated GPU (RTX / RX) and want maximum raw visual fidelity, use the upstream [`dkb-pc-recomp`](https://github.com/Lucas-blip-png/dkb-pc-recomp) project instead.*

---

## Real Benchmarks (Measured)

Tested on a real thin-and-light laptop with **no dedicated GPU**:
- **CPU**: AMD Ryzen 5 7530U (Zen 3, 6 cores / 12 threads)
- **iGPU**: AMD Radeon Vega 7 (7 CU, 486 MiB local Vulkan budget, 16 GB RAM single-channel)
- **Game Version**: Donkey Kong Bananza `3.2.0` (`dkb458752`)

| Scenario (1080p) | Stock Defaults | Low-Spec Edition (`v1.1.0`) | VRAM / RAM Footprint |
| :--- | :--- | :--- | :--- |
| **Title / Menus** | 46–53 FPS | **50–60 FPS** | ~315 MiB VRAM |
| **Calm 3D Gameplay** | 5.6–8.8 FPS (VRAM full) | **52–74 FPS** (`FG 3×`, `over refresh = 0`) | **315 / 486 MiB** VRAM, **4.4 GB** commit |
| **Heavy Scene / Transition** | 3.5–10.9 FPS (`hitch 15–25`) | **38.5–44.4 FPS** (`hitch 0–2`) | **315 MiB** VRAM, **1.5 GB** guest resident |

### iGPU Comparison & Reporting Status

| Integrated GPU (iGPU) | Status | Measured / Expected Performance |
| :--- | :--- | :--- |
| **AMD Radeon Vega 7 (Ryzen 5 7530U)** | **Tested & Verified** | **1080p, 38.5–74.0 FPS** (`FG 3×`), **315 MiB** VRAM |
| **AMD Radeon Vega 8** | Theoretically compatible | Expected similar or slightly faster than Vega 7 *(community reports welcome)* |
| **Intel Iris Xe** | Theoretically compatible | Vulkan 1.3 + `x86-64-v3` supported *(community reports welcome)* |
| **Intel UHD 620 / 630** | Theoretically compatible | Lower internal res recommended (`720p` / `960×540`) *(untested)* |
| **Steam Deck (RDNA 2 APU)** | Theoretically compatible | `x86-64-v3` + Vulkan 1.3 compatible *(Windows tested; Linux upstream)* |

---

## Compatibility Matrix

| Hardware / OS | Category | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Windows 10 / 11 (64-bit) + AMD Vega 7** | **Tested & Verified** | Working | Full playthrough start, saves, `dkb.exe --selftest` 0 failures |
| **Windows 10 / 11 + Modern Intel/AMD x86-64-v3 + Vulkan 1.3** | **Theoretically Compatible** | Ready | Runtime compiled with portable `-O3 -march=x86-64-v3` |
| **Community iGPUs (Iris Xe, UHD, Vega 8, 680M/780M)** | **User Reports Needed** | Open | Share your FPS/VRAM results in GitHub Issues! |

---

## Key Optimizations Included

| Feature | Setting / Tech | Benefit on Low-End / iGPU |
| :--- | :--- | :--- |
| **Universal CPU Build** | `-O3 -march=x86-64-v3` | Compatible with all modern Intel & AMD CPUs (Haswell / Ryzen+) |
| **ASTC to BC3 Compression** | `astc = auto`, `astc_bc = auto` | Lossless on `> 4 GiB` discrete GPUs; automatic GPU BC3 (**4× less VRAM & bandwidth**) on iGPUs and `<= 4 GiB` GPUs |
| **UMA / Shared VRAM Tuning** | `tex_uma_host = 1`, `tex_frame_epoch = 1`, `tex_vram_pressure = 72`, `vram_headroom = 0`, `pool_fini_wait = fence` | Eliminates WDDM paging & trims memory pressure (`~315–390 MiB` VRAM, saves `1.3+ GB` RAM commit) |
| **Smart GPU & Shader Pipeline** | `cs_barrier = game`, `fg_flow` `RADIUS=4` (iGPU), `pipe_prebuild = 1`, `smaa_bypass = 1`, `wb_async = 1` | Fewer global barriers, reduced mid-game stutters & lower driver heap bloat across AMD / Intel / NVIDIA GPUs |
| **v1.3.0 Draw-Path & iGPU Boost** | Draw CPU caches, narrow FG barriers, depth-only FS skip, `upscaler = auto` (Bilinear on iGPU) | **~35% less draw CPU overhead**, **2× real FPS** in heavy 3D on Vega 7 (`~23 real FPS` / `~45 FG FPS`), clean visual output |
| **Stability & Visual Fixes** | Thread-safe `P.cache` lock, `shadow_rate = 0`, bounded CAS/subgroup patches, `60 FPS` default cap | Fixes Intel `igvk64.dll` autosave crash, eliminates shadow flicker, and avoids >60 FPS experimental crashes |
| **Adaptive Threading & Frame Gen** | `replay_async = 1`, `replay_threads = auto` (4 on 8+ thread iGPUs), `frame_gen = 2x` / `3x` + `realtime = 1` | Smooth pacing across laptops and desktops (switch live to `3x` in F1 menu on weak iGPUs) |
| **Desktop Ready** | Auto `dkb.ini`, `Jouer_DKB_Natif.bat`, `dkb.ico`, `.lnk` shortcut | High CPU priority launcher & custom icon created automatically |
| **3-Second Fast Updates** | `.update-cache/` + `Mettre_a_jour_DKB.bat` | Downloads only the compact patch zip and updates runtime + shader translator in ~3 seconds |

---

## How to Install (From Scratch in 1 Click)

### Option A — RecompLauncher (Recommended)
1. Install [**RecompLauncher**](https://recomplauncher.com), search for **Donkey Kong Bananza Recomp (Low-Spec)** (or add the repository), and click **Install**.
2. Drop in your `.nup` file (or `ExeFS` + `RomFS` folders), adjust settings in the UI or Big Picture mode, and click **Play**.

### Option B — Standalone Windows Installer
1. Download **`DKB-LowSpec-Setup-v1.3.2.exe`** (single-file installer) or **`DKB-LowSpec-Setup-v1.3.2-Windows-x64.zip`** from [**Releases**](https://github.com/evolis-game/donkey-kong-bananza-pc-lowspec/releases).
2. Run **`DKB-LowSpec-Setup-v1.3.2.exe`** *(if SmartScreen warns, click More info → Run anyway)* or unpack the `.zip` and run **`DKB-Setup.exe`**.
3. A progress window unpacks the tools, then opens the installer (`FR` / `EN` / `RU` supported).
4. Select:
   - Your **`.nup`** file *(or tick **Advanced** to select existing `ExeFS` and `RomFS` folders)*
   - Your **Game language**
   - Your **Install folder**
5. Click **Install**. Once finished, launch **`Donkey Kong Bananza`** (shortcut) or **`Jouer_DKB_Natif.bat`**.

---

## How to Update (3-Second Fast Updater)

No `.nup` file or 45-minute recompile needed:
1. Double-click **`Mettre_a_jour_DKB.bat`** in your game folder.
2. It downloads the latest `dkb-lowspec-patch-*.zip` (~9.9 MB), merges new settings into `dkb.ini` **while keeping your language**, relinks `dkb.exe` in **~3 seconds** using `.update-cache/`, and runs `dkb.exe --selftest`.
