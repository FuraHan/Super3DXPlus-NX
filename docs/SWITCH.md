# Super3DX+NX — Nintendo Switch port

`platform/switch/` builds `super3dx+nx.nro`, a Nintendo Switch homebrew port of
upstream **Super3DX+ v1.1.2** using **devkitA64 + libnx + switch-sdl2 + switch-mesa**.
It includes a dedicated Switch frontend (`main_switch.c`), 2-player local vertical
split-screen versus (`splitscreen.c`), native Switch HD Rumble, official Horizon OS
DVFS clock boost via `clkrst` (`sys-clk` compatible), physical Switch button labels,
and POSIX/GLES shims (`nxport.h`, `include/sys/mman.h`) so upstream `src/` files
stay unmodified.

> Status: **tested on Switch hardware with the Export (English) build.** The
> Japan (JPN) build has not been tried on Switch; use it at your own risk and
> report problems. The Makefile tracks the current devkitPro packages
> (devkitA64, libnx, switch-sdl2, switch-mesa, switch-zlib).

## 1. Download the NRO or ZIP (no build needed)

If you just want to play, download `super3dx+NX.zip` from
[GitHub Releases](https://github.com/dev1ce369/super3dx-plus-nx/releases/latest).
The ZIP contains:

```text
super3dx+NX/
└── switch/
    └── super3dx+nx.nro
```

Unzip it and copy `super3dx+nx.nro` into `sdmc:/switch/super3dx+nx/` beside your
own converted `data/` folder; do not copy the whole extracted folder. A standalone
`super3dx+nx.nro` is also attached if you prefer it. The executable is only our
code — it contains **no game data**. You must make the converted `data/` folder
yourself from your own legally obtained dump; see
[Section 4](#4-install-on-the-sd-card) for the exact layout.

## 2. What you need to build it yourself

Build on Linux, macOS or Windows with devkitPro's MSYS2 shell (not plain
PowerShell):

1. Install devkitPro with **devkitA64** and **libnx**:
   <https://devkitpro.org/wiki/Getting_Started/devkitPro>
2. In the MSYS2 shell, install the Switch toolchain and the SDL2/GLES2/zlib ports:

   ```bash
   pacman -S switch-dev switch-sdl2 switch-mesa switch-zlib
   ```

   If you prefer not to run the elevated Windows installer, you can extract the
   `msys-<version>.7z` named in `https://downloads.devkitpro.org/devkitProUpdate.ini`
   into `C:\devkitPro`, replace `#{DEVKITPRO}` and `#{PROFILES_ROOT}` in
   `msys2/etc/fstab` with `C:/devkitPro` and your Windows profile directory, then
   run `pacman -Syu` from that MSYS2 shell before the command above.

3. Export `DEVKITPRO` (the devkitPro installer normally does this in its shell):

   ```bash
   export DEVKITPRO=/opt/devkitpro      # Linux/macOS; MSYS2 uses /c/devkitPro
   ```

4. Generate the game-derived tables and physics from **your own** dump first,
   on any machine that has already run the normal setup:

   ```bash
   python build.py refresh "<your 3DX+ dump folder>"
   ```

   The `make` build needs the generated `src/phys/phys_rc.c`, `src/cardb.h`,
   etc. It deliberately does not embed any game data in the NRO.

## 3. Build

```bash
make -C platform/switch
# or, from the project root:
python build.py switch
```

On **Linux x86_64**, if system `DEVKITPRO` is not installed, `python3 build.py switch`
(or `python3 platform/switch/build_switch.py`) automatically downloads a self-contained
portable devkitPro toolchain into `platform/switch/.devkitpro/` (which can be deleted
at any time with `python3 platform/switch/build_switch.py clean-dkp`).

On Windows, `python build.py switch` launches devkitPro's MSYS2 shell itself
(`C:\devkitPro\msys2\usr\bin\bash.exe` by default), so `make` does not have to be
on your normal PATH. Set `DEVKITPRO` to your install folder if you used another
location.

The result is:

```text
platform/switch/super3dx+nx.nro
```

The build target name (`TARGET`) and the installed folder are both
`super3dx+nx`, so the file keeps its name when copied into the homebrew folder.

## 4. Install on the SD card

### Step A — make the converted data on a PC

The NRO does **not** contain the game. You first need the converted `data/`
folder, made from your own legally obtained dump (a folder containing `main`
and `data/`):

```bash
python build.py data "<your 3DX+ dump folder>"
# or, if you already converted it before:
python build.py refresh "<your 3DX+ dump folder>"
```

That creates a `data/` folder in the project root (`menu.bin` must be inside it,
about 2.95 GB / 1,890 files for the Export build). This is the folder that goes
on the Switch — **not** the raw dump's `data/` folder and not the `main` file.

### Step B — copy this exact layout to the SD card

If you downloaded the ZIP, extract `super3dx+nx.nro` from
`super3dx+NX/switch/` first. The ZIP folder is only packaging; the SD card must
still use the layout below.

```text
sdmc:/switch/
└── super3dx+nx/
    ├── super3dx+nx.nro       ← extracted from the ZIP, or standalone NRO
    ├── data/                 ← the whole converted data folder from the PC
    │   ├── menu.bin
    │   ├── cars/
    │   ├── sound/
    │   ├── ...
    └── save/                 ← created automatically on first launch
```

The NRO and `data/` must be **siblings directly inside** `super3dx+nx/`. Do not
nest another folder inside, and do not rename the NRO or the `data` folder. The
game looks for `sdmc:/switch/super3dx+nx/data/menu.bin`; if it is missing, it
writes the reason to `save/log.txt` and exits.

### Step C — launch

- Put the SD card back in the Switch and launch **super3dx+nx** from the
  Homebrew Menu.
- Menus use touch; racing uses a Pro Controller or Joy-Con through SDL.
- Press **HOME** to return to the Homebrew Menu.
- `save/` holds cards, settings and the log. Back it up before replacing the
  NRO if you want to keep progress.

Never upload your dump, converted `data/`, or `save/` folder. The released NRO
contains only this project's code, so it can be shared on its own.

## 5. Controls

Physical Nintendo Switch button labels match the in-game labels (`A` is the physical
East button, `B` is South, etc.). All controls can be rebound in **CONTROLS** and are
saved to `save/bindings`.

| Switch Input | Menu Action (Default) | Race Action (Default) |
| :--- | :--- | :--- |
| **A** (East) | Confirm / OK | Gas (Digital) |
| **B** (South) | Back / Cancel | Brake (Digital) |
| **ZR** | — | Gas (Trigger) |
| **ZL** | Back / Cancel | Brake (Trigger) |
| **R** | — | Shift Up |
| **L** | — | Shift Down |
| **Y** (West) | View / Change Screen | Change Camera View |
| **X** (North) | — | Headlight Flash |
| **+ (Plus)** | Start / Confirm | Pause Race |
| **- (Minus)** | View / Change Screen / Pair Joy-Con (VS Lobby) | Change Camera View |
| **Left Stick / D-Pad** | Navigate Menus | Steer Left / Right (D-Pad Up/Down also Shift) |
| **Touchscreen** | Tap Menu Buttons | Touch HUD (if launched with `--hud touch`) |

- **Versus (LAN / Online):** Uses the shared `net.c` / `vs_host.c` implementation (protocol `VS_BUILD 173` in v1.1.2). All machines must run the same protocol version.

## 6. 2-Player Local Split-Screen Versus

Play **2-Player Local Vertical Split-Screen Versus** (`640×720` Left for Player 1,
`640×720` Right for Player 2) on a single Switch with either full controllers (Pro
Controller, Dual Joy-Con, Handheld + Wireless) or two **Single Horizontal Joy-Cons**:

1. Go to **PLAY → VERSUS → LOCAL BATTLE (LAN)** and select **HOST A GAME**.
2. Press **`-` (Minus)** (or **`Y` / West** on a horizontal single Joy-Con) on the
   Versus Lobby screen to open the official **Nintendo Switch Controller Pairing Applet**
   (`hidLaShowControllerSupport`). Press **`SL + SR`** on detached Joy-Cons for single
   horizontal mode, or **`L + R`** on full controllers.
3. Press **`+` or `A`** on Controller 2 to join, use **`L` / `R`** (or **`SL` / `SR`**)
   to switch between **Saved Garage** and **New Car Select**, and press **`A`** to mark
   **2P READY**.
4. Player 1 starts the race and picks the course and time of day. Both players get
   independent cameras, HUD gauges/minimaps, and independent HD Rumble.

| Single Horizontal Joy-Con Input | Action |
| :--- | :--- |
| **Analog Stick (Rotated 90°)** | Steer Left / Right & Navigate Menus |
| **Right Face Button** (`Down` on L, `X` on R) | Gas / Confirm (`A`) |
| **Bottom Face Button** (`Left` on L, `A` on R) | Brake / Back (`B`) |
| **`SR` / `SL`** | Shift Up / Shift Down (Next / Prev Tab) |
| **Top Face Button** (`Right` on L, `Y` on R) | Change Camera View |
| **Left Face Button** (`Up` on L, `B` on R) | Headlight Flash (Race) / Pair Joy-Con (Lobby) |

## 7. Performance, Clocks & Known Limits

- **DVFS Clock Boost (`clkrst`):** On startup, `main_switch.c` requests Horizon OS's
  official maximum DVFS table clocks (`1785 MHz CPU / 768 MHz GPU (460.8 MHz fallback) / 1600 MHz EMC`)
  and immediately closes the `clkrst` sessions so `sys-clk` / overclock overlays can
  still override clocks at any time. Original clocks are restored on exit.
- **Full RAM Mode Required:** Always launch via **Title Takeover** (hold `R` while
  launching an installed title) or a forwarder — Applet Mode does not have enough RAM.

- The homebrew uses GLES2 through switch-mesa. If the screen stays black, check
  `save/log.txt`; the first thing to try is removing the `-lEGL -lGLESv2` from
  `LIBS` in `platform/switch/Makefile` if your switch-sdl2 already links them.
- Music and movies come from `platform/sdl2/bgm.c` and `movie.c`; they need the
  Ogg/Vorbis files that the converter puts in `data/`.
- The Release NRO has a custom 256×256 icon. Source checkouts do not include
  that artwork: add your own `platform/switch/icon.jpg` if you want a custom
  Homebrew Menu tile; otherwise devkitPro's default icon is used.
- This build has not been signed for retail firmware; run it through the
  Homebrew Menu as usual.

## 8. Publishing a fork

Keep the source tree source-only: keep the MIT license, `NOTICE` and credits,
and never commit the converted `data/`, the arcade dump, generated game-derived
sources, an APK, or any binary containing game data. A separately built NRO that
contains only this project's code can be attached to a GitHub Release as a
convenience, with the install steps above and a clear note that users must
supply their own converted data.
