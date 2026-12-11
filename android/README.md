# Gundam Wing Endless Duel — Android port

Status: experimental native build driver only. No APK or gameplay test yet.

## A01: ARM64 cross-build

Use a recursive checkout of this branch, a privately obtained original Japanese ROM matching the root rom_identity.txt, Python 3, Rust/native generation prerequisites, CMake, Ninja, and Android NDK r28 or newer (Linux/macOS build host recommended).

```sh
git clone --branch android-port --recurse-submodules https://github.com/TanzAiheart/GundamWingEndlessDuelSNESRecomp.git
cd GundamWingEndlessDuelSNESRecomp
python3 android/build_native.py --rom /private/original.sfc --ndk /path/to/ndk --build-dir /work/gwed-android --cache /work/gwed-cache
```

The script validates the original ROM, invokes host-side code generation, then uses the NDK to build a native AArch64 shared library. It requires Android-aware pinned engine sources; if they are absent, audit the exact gitlink revision before changing either dependency. Do not blindly track upstream main. The script does not generate a desktop executable and does not put ROMs or generated code into Git.

## Implementation milestones

- A01: confirm pinned engine/UI revisions, run code generation, compile libmain.so, inspect SDL entry symbols, dependencies and 16 KiB ELF alignment.
- A02: wire SDL Android activity/Gradle packaging, private storage and SAF ROM picker, stage the existing verified mod catalog and localization data. Build debug APK; no bundled original ROM.
- A03: implement responsive landscape controls (D-pad, six face/shoulder buttons, Start/Select), gamepad mapping, multitouch and release-on-focus-loss; verify local multiplayer.
- A04: test title screen, story and versus matches, sound, pause/resume, saves, widescreen, localization, flash reduction and frame pacing; test native ARM64 on physical hardware.
- A05: audit optional netplay and shader compatibility, APK signing, release packaging and desktop regression checks.

Keep desktop main unchanged. Preserve original ROM identity and existing title gameplay hooks. Prefer shared SDL3 Android host over importing an older title-specific SDL2 runtime; DKC2 Android is a reference for mobile UX, not a drop-in engine replacement. No feature is claimed working until validated.

Reference: https://github.com/RetroPortingToolKit/snesrecomp and https://github.com/deivid22srk/DKC2-Android-Port/blob/main/docs/PORT_ANDROID.md
