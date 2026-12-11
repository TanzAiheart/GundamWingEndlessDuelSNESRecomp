#!/usr/bin/env python3
"""Experimental Android ARM64 native build; does not package an APK."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TARGET = "GundamWingEndlessDuelSNESRecomp"

def run(*args):
    subprocess.run([str(x) for x in args], cwd=ROOT, check=True)

def verify_rom(path):
    identity = dict(line.split(" = ", 1) for line in
                    (ROOT / "rom_identity.txt").read_text().splitlines()
                    if " = " in line)
    size = int(identity["rom_size"])
    if path.stat().st_size not in (size, size + 512):
        raise ValueError("Unexpected ROM size")
    data = path.read_bytes()
    if len(data) == size + 512:
        data = data[512:]
    if hashlib.sha256(data).hexdigest() != identity["expected_sha256"]:
        raise ValueError("Wrong Japanese ROM revision (SHA-256 mismatch)")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rom", type=Path, required=True)
    p.add_argument("--ndk", type=Path, required=True)
    p.add_argument("--build-dir", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--cmake", default="cmake")
    a = p.parse_args()
    rom, ndk, build, cache = [v.expanduser().resolve() for v in
                              (a.rom, a.ndk, a.build_dir, a.cache)]
    if a.jobs < 1 or build == ROOT or build in ROOT.parents or build == cache:
        p.error("Use a separate build and cache directory and positive jobs")
    verify_rom(rom)
    toolchain = ndk / "build/cmake/android.toolchain.cmake"
    if not toolchain.is_file():
        p.error("Invalid Android NDK directory")
    engine = ROOT / "snesrecomp"
    ui = ROOT / "recomp-ui"
    for path in (engine / "tools/build_game.py", engine / "cmake/SnesGame.cmake",
                 engine / "runner/src/desktop/android_host.c",
                 engine / "runner/src/desktop/android_present.c",
                 ui / "recomp_ui.cmake"):
        if not path.is_file():
            p.error(f"Missing pinned Android dependency: {path}; initialize submodules and audit engine revision")
    if not shutil.which(a.cmake) or not shutil.which("ninja"):
        p.error("CMake and Ninja must be installed")
    build.mkdir(parents=True, exist_ok=True)
    if (build / "CMakeCache.txt").exists():
        old = (build / "CMakeCache.txt").read_text(errors="replace")
        if "ANDROID_ABI:UNINITIALIZED=arm64-v8a" not in old and "ANDROID_ABI:STRING=arm64-v8a" not in old and "ANDROID_ABI:INTERNAL=arm64-v8a" not in old:
            p.error("Use a fresh Android build directory (existing CMake cache)")
    run(sys.executable, engine / "tools/build_game.py", "--title", ROOT,
        "--rom", rom, "--build-dir", build, "--cache", cache,
        "--profile", "release", "--purpose", "player", "--jobs", a.jobs,
        "--cmake", a.cmake, "--generate-only")
    # Match the pinned engine Android packaging path and source hashes.
    sys.path.insert(0, str(engine / "tools"))
    from build_android import fetch
    dependencies = cache / "android-dependencies"
    fetch(ROOT / "android/sources.json", dependencies)
    metadata = json.loads((ROOT / "title.json").read_text())
    generated = build / metadata.get("generated_dir", "generated")
    if not (generated / "funcs.h").is_file():
        raise RuntimeError("Generated functions header missing")
    run(a.cmake, "-S", ROOT, "-B", build, "-G", "Ninja",
        "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=OFF",
        "-DCMAKE_TOOLCHAIN_FILE=" + str(toolchain),
        "-DANDROID_ABI=arm64-v8a", "-DANDROID_PLATFORM=android-26",
        "-DANDROID_STL=c++_static", "-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON",
        "-DSNESRECOMP_ROOT=" + str(engine), "-DRECOMP_UI_ROOT=" + str(ui),
        "-DSNESRECOMP_BUILD_PROFILE=release", "-DSNESRECOMP_BUILD_PURPOSE=player",
        "-DSNESRECOMP_ENGINE_PATH=hle", "-DSNESRECOMP_GENERATED_DIR=" + str(generated),
        "-DSNESRECOMP_SELECTED_EXECUTABLE=" + TARGET,
        "-DSNESRECOMP_ANDROID_DEPENDENCIES=" + str(dependencies),
        "-DSNESRECOMP_SDL_BACKEND=SDL2")
    run(a.cmake, "--build", build, "--target", TARGET, "--parallel", a.jobs)
    library = build / "libmain.so"
    with library.open("rb") as f:
        header = f.read(64)
    if (header[:6] != b"\x7fELF\x02\x01" or
        int.from_bytes(header[16:18], "little") != 3 or
        int.from_bytes(header[18:20], "little") != 183):
        raise RuntimeError("Output is not an AArch64 ELF shared library")
    print(f"Native library: {library}")
    print("APK packaging, entry-point exports and on-device validation remain required.")

if __name__ == "__main__":
    main()
