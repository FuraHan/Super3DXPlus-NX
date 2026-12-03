"""The Nintendo Switch setup (`python build.py switch-setup [build_folder]`, or setup-switch.bat / ./setup-switch.sh):
run it AFTER building a desktop port (Windows, Linux, or macOS) with setup.bat / ./setup.sh.

It reuses the already-converted `data/` folder from an existing desktop build
(e.g. Super3DXPlus-Export/ or Super3DXPlus-Japan/, either inside this repo or
passed from another folder), ensures the generated C sources + synchronized
phys.img exist for this version, compiles platform/switch/super3dx+nx.nro, and
stages output-switch/switch/super3dx+nx/ ready to copy to the Switch SD card."""
import json
import os
import shutil
import sys
import time

from setupkit import ROOT, say, ask, step, which, game_from, browse_folder, run_logged, explain_failure

# Generated C sources required to compile the Switch NRO (created by `build.py gensrc` / `./setup.sh`).
REQUIRED_GEN = [
    "src/phys/phys_rc.c",
    "src/phys/rc_addr.h",
    "src/cardb.h",
    "src/halodb.h",
    "src/spriteids.h",
    "src/storynight.h",
    "src/stagefxdb.h",
    "src/traildb.h",
]


def _read_build_info(folder):
    p = os.path.join(folder, "build-info.json")
    if os.path.isfile(p):
        try:
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
    return {}


def _inspect_build_path(path):
    """Resolve a user-provided path to (build_folder, data_dir, info) or None.
    Accepts:
      - A finished port folder (e.g. Super3DXPlus-Export/ containing data/menu.bin)
      - A macOS .app bundle (Super3DX+.app/Contents/Resources/data/menu.bin)
      - A converted data/ folder directly (containing menu.bin)
      - A Super3DXPlus repo folder containing Super3DXPlus-Export/ or Super3DXPlus-Japan/
    """
    if not path:
        return None
    p = os.path.abspath(os.path.expanduser(path.strip().strip('"').strip("'")))
    if not os.path.isdir(p):
        return None

    # 1. Direct finished build folder with build-info.json (e.g. Super3DXPlus-Export/)
    if os.path.isfile(os.path.join(p, "build-info.json")) and os.path.isfile(os.path.join(p, "data", "menu.bin")):
        return p, os.path.join(p, "data"), _read_build_info(p)

    # 2. A Super3DXPlus repo directory containing finished Super3DXPlus-* builds
    found = _scan_builds_in(p)
    if len(found) == 1:
        return found[0]
    if len(found) > 1:
        return _prompt_pick_build(found)

    # 3. Direct folder with data/menu.bin (even without build-info.json)
    if os.path.isfile(os.path.join(p, "data", "menu.bin")):
        return p, os.path.join(p, "data"), _read_build_info(p)

    # 4. macOS .app bundle
    mac_res = os.path.join(p, "Contents", "Resources")
    if os.path.isfile(os.path.join(mac_res, "data", "menu.bin")):
        return p, os.path.join(mac_res, "data"), _read_build_info(os.path.dirname(p))

    # 5. Direct converted data/ folder
    if os.path.isfile(os.path.join(p, "menu.bin")):
        parent = os.path.dirname(p)
        return parent, p, _read_build_info(parent)

    return None


def _scan_builds_in(directory):
    """Return list of (folder, data_dir, info) for Super3DXPlus-* finished builds in directory."""
    builds = []
    if not os.path.isdir(directory):
        return builds
    for name in sorted(os.listdir(directory)):
        if not name.startswith("Super3DXPlus-"):
            continue
        d = os.path.join(directory, name)
        data_dir = os.path.join(d, "data")
        if os.path.isdir(d) and os.path.isfile(os.path.join(data_dir, "menu.bin")):
            builds.append((d, data_dir, _read_build_info(d)))
    return builds


def _prompt_pick_build(builds):
    say("\nMore than one existing build was found:")
    for i, (d, _, inf) in enumerate(builds, 1):
        say("  %d) %s  (%s version, built %s)" % (i, d, inf.get("region", "?"), inf.get("built", "?")))
    pick = ask("Which one should be used for Nintendo Switch? [1] ", "1")
    idx = int(pick) - 1 if pick.isdigit() and 1 <= int(pick) <= len(builds) else 0
    return builds[idx]


def choose_existing_build(hint_path=None):
    """Find an already-built port (Linux/Windows/macOS) in ROOT or from hint_path / prompt."""
    if hint_path:
        res = _inspect_build_path(hint_path)
        if res:
            return res
        say("\nCould not find a converted Super3DX+ build (with data/menu.bin) at:\n    %s" % hint_path)

    builds = _scan_builds_in(ROOT)
    # Also detect a root-level converted data/ folder (e.g. from `python build.py data <dump>`)
    if not builds and os.path.isfile(os.path.join(ROOT, "data", "menu.bin")):
        builds.append((ROOT, os.path.join(ROOT, "data"), {}))

    if len(builds) == 1:
        return builds[0]
    if len(builds) > 1:
        return _prompt_pick_build(builds)

    say("\nNo finished Super3DX+ build was found in this folder.")
    say("Run the main setup first (./setup.sh or setup.bat) to build the Linux/Windows/macOS port,")
    say("OR point to an already-built port folder from another directory (e.g. Super3DXPlus-Export/).")
    while True:
        ans = ask("\nPath to an existing Super3DXPlus-* build folder (Enter to browse, q to quit): ")
        if ans.lower() == "q":
            return None
        chosen = _inspect_build_path(ans or browse_folder() or "")
        if chosen:
            return chosen
        say("That folder does not contain a finished build with data/menu.bin. Try again or press q to quit.")


def _have_all_generated():
    return all(os.path.isfile(os.path.join(ROOT, f)) for f in REQUIRED_GEN)


def _sync_dir(src_dir, dst_dir):
    """Copy src_dir into dst_dir, skipping files that already match by size and mtime."""
    os.makedirs(dst_dir, exist_ok=True)
    copied = 0
    skipped = 0
    for dp, _, fns in os.walk(src_dir):
        rel = os.path.relpath(dp, src_dir)
        out_dp = dst_dir if rel == "." else os.path.join(dst_dir, rel)
        os.makedirs(out_dp, exist_ok=True)
        for fn in fns:
            s = os.path.join(dp, fn)
            d = os.path.join(out_dp, fn)
            try:
                st = os.stat(s)
                if os.path.isfile(d):
                    dt = os.stat(d)
                    if dt.st_size == st.st_size and int(dt.st_mtime) == int(st.st_mtime):
                        skipped += 1
                        continue
            except OSError:
                pass
            shutil.copy2(s, d)
            copied += 1
    return copied, skipped


def run(build_py, jobs=None, build_path=None):
    total = 4
    say("")
    say("Super3DX+ NX setup for Nintendo Switch")
    say("Reuses an already-built desktop port (Linux/Windows/macOS) so you don't have to")
    say("re-run the full asset conversion. Only the Switch NRO (and C sources if needed) are built.")

    # 1 ------------------------------------------------------------------------------------------------------------
    step(1, total, "find your already-built Super3DX+ port")
    chosen = choose_existing_build(build_path)
    if not chosen:
        return 1
    folder, data_dir, info = chosen
    region = info.get("region", "Unknown")
    say("Using build: %s (region: %s)" % (folder, region))
    say("Converted data: %s" % data_dir)

    # 2 ------------------------------------------------------------------------------------------------------------
    step(2, total, "verify generated C sources and physics")
    log = os.path.join(ROOT, "build", "logs", "setup-switch-%s.txt" % time.strftime("%Y%m%d-%H%M%S"))
    same_repo = os.path.commonpath([os.path.realpath(ROOT), os.path.realpath(folder)]) == os.path.realpath(ROOT)
    other_builds = _scan_builds_in(ROOT)
    # Reuse existing generated src/ files directly only when they are already present in ROOT,
    # belong to this repo, and there isn't an ambiguous second region build in ROOT.
    need_gensrc = (not _have_all_generated()) or (not same_repo) or (len(other_builds) > 1)
    regenerated_phys = False

    if not need_gensrc:
        say("Generated C sources and physics in src/ are already present for this build; skipping gensrc.")
    else:
        if not _have_all_generated():
            say("Some v1.1.2 generated C headers or src/phys/phys_rc.c are missing in this repo.")
        else:
            say("Regenerating C sources + phys.img so the Switch NRO matches the selected build.")
        game = info.get("game_dir")
        if not game or not os.path.isfile(os.path.join(game, "main")):
            say("\nTo generate the matching C headers and physics (fast — does NOT redo asset conversion),")
            say("point to your WMMT 3DX+ arcade dump folder (the one with `main` and `data/`):")
            game = None
            while not game:
                a = ask("Arcade dump folder (Enter to browse, q to quit): ")
                if a.lower() == "q":
                    return 1
                game = game_from(a or browse_folder() or "")
        zig_exe = os.path.join(ROOT, ".super3dx", "zig", "zig.exe" if os.name == "nt" else "zig")
        if not which("c++filt") and not os.path.isfile(zig_exe):
            say("Setting up Zig (C++ demangler for physics recompiler)...")
            rc = run_logged([sys.executable, build_py, "setup-zig"], log)
            if rc:
                explain_failure(log, rc)
                return 1
        say("Running fast source + physics generation (log: %s)..." % os.path.relpath(log, ROOT))
        rc = run_logged([sys.executable, build_py, "gensrc", game], log)
        if rc:
            explain_failure(log, rc)
            return 1
        regenerated_phys = True

    # 3 ------------------------------------------------------------------------------------------------------------
    step(3, total, "compile Nintendo Switch NRO (super3dx+nx.nro)")
    rc = run_logged([sys.executable, build_py, "switch"], log)
    if rc:
        say("\nSwitch compilation failed. See log: %s" % log)
        return 1

    nro_src = os.path.join(ROOT, "platform", "switch", "super3dx+nx.nro")
    if not os.path.isfile(nro_src):
        say("\nERROR: Expected compiled NRO not found at %s" % nro_src)
        return 1

    # 4 ------------------------------------------------------------------------------------------------------------
    step(4, total, "stage SD card folder (output-switch/)")
    out_dir = os.path.join(ROOT, "output-switch", "switch", "super3dx+nx")
    out_data = os.path.join(out_dir, "data")
    os.makedirs(out_data, exist_ok=True)

    shutil.copy2(nro_src, os.path.join(out_dir, "super3dx+nx.nro"))
    say("Staging converted data from %s ..." % data_dir)
    copied, skipped = _sync_dir(data_dir, out_data)
    say("  data files: %d copied, %d already up to date" % (copied, skipped))

    # Always keep data/phys.img synchronized with the exact phys_rc.c compiled into the NRO.
    root_phys_img = os.path.join(ROOT, "data", "phys.img")
    if regenerated_phys and os.path.isfile(root_phys_img):
        shutil.copy2(root_phys_img, os.path.join(out_data, "phys.img"))
        say("  updated data/phys.img to match the newly compiled NRO.")

    if not os.path.isfile(os.path.join(out_data, "menu.bin")):
        say("\n[WARNING] %s was not found! The game will not boot without a complete converted data/ folder." % os.path.join(out_data, "menu.bin"))

    say("")
    say("=" * 78)
    say("DONE! Nintendo Switch build ready:")
    say("  %s" % out_dir)
    say("")
    say("Copy the contents of:")
    say("  %s" % os.path.join(ROOT, "output-switch"))
    say("to the root of your Switch SD card (sdmc:/), then launch via Title Takeover")
    say("(hold R while opening any installed title) for Full RAM mode.")
    say("Never share output-switch/ or data/ — they contain your converted game data.")
    say("=" * 78)
    return 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    sys.exit(run(os.path.join(ROOT, "build.py"), None, arg))
