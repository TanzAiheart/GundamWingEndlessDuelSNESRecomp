# Gundam Wing Endless Duel — Android port

Status: native CI and experimental APK packaging committed. No native binary or gameplay test yet.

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

Keep desktop main unchanged. Preserve original ROM identity and existing title gameplay hooks. Use the pinned shared engine Android dependency path (SDL2 2.32.8 and portable presenter) rather than the desktop-default SDL3 path for A01. DKC2 Android is a reference for mobile UX, not a drop-in engine replacement. SDL3 can be evaluated after a working baseline. No feature is claimed working until validated.

Reference: https://github.com/RetroPortingToolKit/snesrecomp and https://github.com/deivid22srk/DKC2-Android-Port/blob/main/docs/PORT_ANDROID.md

## A01 checkpoint — 2026-12-12

User-supplied ROM ZIP: inspected locally; extracted member is headerless, 2097152 bytes, CRC32 C0AECDCA, SHA-256 dd94308d822636c6ddf73c5e2644c84f2eb8fb4d9201150fc5f37d44d6f423f1. All match title identity. No ROM or generated source uploaded.

Verified title gitlinks: engine 72cecbd6fd27aeaed5e37686eeff3e81044f8e0f; UI 5faf8cddbc67d370453f8783d52b4cd438c08dd4. Engine revision includes Android host/presenter, SnesAndroidDependencies.cmake and tools/build_android.py. Android dependency lock adapted from F-ZeroForever commit 824a410d3e65a0ce889d5bd5faa034dc02609941; MIT notice in THIRD_PARTY_FZERO_LICENSE.txt. No dependency pin change. NDK build and APK remain unverified: local execution sandbox lacks Android NDK, Rust and network access. Run using a configured external build host with private ROM; do not publish the ROM. Netplay dependencies and SDL_main symbol still require actual link and ELF inspection.

## Experimental APK build (A01/A02)

The Android ARM64 Actions workflow runs a ROM-free source preflight on branch pushes. To run the gated native build, set repository variables GWED_ROM_REPO (private owner/repo) and GWED_ROM_ASSET_ID (numeric release asset ID), and repository Actions secret GWED_ROM_TOKEN (read-only access to the private repo). The original ZIP or .sfc stays private; the retrieval script verifies the identity and refuses public ROM repositories. If the workflow does not appear in the manual run menu, it has not been added to the default branch; a new android-port push triggers it. Do not expose the token or commit ROM data.

The workflow builds the ARM64 library, checks SDL_main and ELF page alignment, stages native libraries and title mod assets, compiles a debug APK using JDK 17 / Gradle 8.9 / AGP 8.7.3, verifies the APK signature and ZIP alignment, and optionally uploads only the APK and SHA256SUMS when repository variable GWED_UPLOAD_DEBUG_APK=true. This fork is public, so artifact upload is disabled by default. Enable it only if you accept that others may access the resulting APK. The initial launcher imports and validates the extracted headerless original .sfc into app-private storage. First gameplay test requires a physical controller; touch controls, fullscreen behavior, saves, localization and netplay remain untested. No compiled APK has yet been verified. Keep main unchanged.
