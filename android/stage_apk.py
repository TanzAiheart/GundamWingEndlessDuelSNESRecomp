"""Stage only selected native libraries, SDL Java glue and title mod data."""
import argparse
from pathlib import Path
import shutil
import subprocess
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("build","cache","ndk","output"):
        p.add_argument("--"+k, type=Path, required=True)
    a = p.parse_args()
    build,cache,ndk,out = [getattr(a,k).resolve() for k in ("build","cache","ndk","output")]
    if out.exists():
        raise ValueError("Use a fresh staging directory")
    libs = out/"jniLibs"/"arm64-v8a"
    libs.mkdir(parents=True)
    main = build/"libmain.so"
    candidates = sorted({x.resolve() for x in build.rglob("libSDL2.so")})
    if len(candidates)!=1:
        raise ValueError("Expected exactly one SDL2 shared library: "+str(candidates))
    readelf = next(ndk.glob("toolchains/llvm/prebuilt/*/bin/llvm-readelf"))
    for src,name in [(main,"libmain.so"),(candidates[0],"libSDL2.so")]:
        data = src.read_bytes()
        if data[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H",data,18)[0]!=183:
            raise ValueError("Non-AArch64 library: "+name)
        phoff = struct.unpack_from("<Q",data,32)[0]
        entsize,count=struct.unpack_from("<HH",data,54)
        for i in range(count):
            typ,flags,off,va,pa,fs,ms,align=struct.unpack_from("<IIQQQQQQ",data,phoff+i*entsize)
            if typ==1 and (align<16384 or (va-off)%16384):
                raise ValueError("16 KiB alignment failed: "+name)
        symbols=subprocess.check_output([str(readelf),"--dyn-syms","--wide",str(src)],text=True)
        if name=="libmain.so" and not any(re.search(r"\bSDL_main$",line) and " UND " not in line for line in symbols.splitlines()):
            raise ValueError("Missing exported SDL_main")
        shutil.copyfile(src,libs/name)
    java=cache/"android-dependencies/SDL/android-project/app/src/main/java/org/libsdl"
    shutil.copytree(java,out/"java/org/libsdl")
    shutil.copytree(ROOT/"mods/preloaded/packages",out/"assets/mods/preloaded/packages")
    # Verify package inputs do not accidentally contain a ROM.
    for f in out.rglob("*"):
        if f.is_file() and f.suffix.lower() in (".sfc",".smc",".rom",".zip"):
            raise ValueError("Unexpected game archive in APK staging: "+str(f))
if __name__=="__main__":
    main()
