"""Build both Cortex-M4 images from the source lists in the Keil projects."""
import argparse
import os
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from prepare import ROOT, prepare

TARGETS = {"TickBand_Boot": (0x08000000, 0x8000), "TickBand": (0x0800C000, 0x74000)}
CPU = ["-mcpu=cortex-m4", "-mthumb", "-mfpu=fpv4-sp-d16", "-mfloat-abi=hard"]
GCC = Path("firmware/gcc")
PREFIX = "arm-none-eabi-"


def run(tool, *args):
    subprocess.run([PREFIX + tool, *args], check=True)


def build(name, jobs):
    address, capacity = TARGETS[name]
    folder = Path("firmware") / name / "MDK-ARM"
    target = ET.parse(folder / (name + ".uvprojx"))
    opts = target.find(".//Cads/VariousControls")
    includes = []
    for entry in opts.findtext("IncludePath").split(";"):
        path = folder / entry.replace("\\", "/")
        includes.append("-I" + str(GCC / "ARM_CM4F" if "RVDS" in entry else path))
    sources = [GCC / "startup_stm32f411xe.s", GCC / "syscalls.c"]
    for node in target.findall(".//FilePath"):
        path = folder / node.text.replace("\\", "/")
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.suffix == ".c":
            sources.append(GCC / "ARM_CM4F/port.c" if "RVDS" in path.parts else path)
    out = Path("build") / name
    out.mkdir(parents=True, exist_ok=True)
    flags = CPU + ["-Os", "-std=gnu11", "-ffunction-sections", "-fdata-sections",
                   "-fcommon", "-fno-strict-aliasing", "-finput-charset=UTF-8"]
    flags.extend("-D" + arg for arg in opts.findtext("Define").split(","))
    flags.extend(includes)

    def compile_one(item):
        index, src = item
        obj = out / f"{index:03}_{src.stem}.o"
        try:
            run("gcc", *flags, "-c", src, "-o", obj)
        except subprocess.CalledProcessError:
            return None
        return obj

    with ThreadPoolExecutor(jobs) as pool:
        objects = list(pool.map(compile_one, enumerate(sources)))
    if None in objects:
        sys.exit(f"{name}: {objects.count(None)} compilation units failed")
    # Response file avoids the Windows command line length limit.
    rsp = out / "objects.rsp"
    rsp.write_text("\n".join(p.as_posix() for p in objects), encoding="ascii")
    elf = out / (name + ".elf")
    link = ["--specs=nano.specs", "--specs=nosys.specs",
            f"-Wl,--defsym=flash_start={address},--defsym=flash_size={capacity}",
            "-T", GCC / "stm32f411.ld", f"-Wl,--gc-sections,-Map={out.as_posix()}/{name}.map"]
    if name == "TickBand":
        link.extend(["-u", "_printf_float"])
    run("gcc", *CPU, *link, "@" + str(rsp), "-lm", "-o", elf)
    run("size", elf)
    binary = elf.with_suffix(".bin")
    run("objcopy", "-O", "binary", elf, binary)
    run("objcopy", "-O", "ihex", elf, elf.with_suffix(".hex"))
    image = binary.read_bytes()
    sp, reset = struct.unpack_from("<II", image)
    if not (sp == 0x20020000 and reset & 1 and address <= reset - 1 < address + len(image)
            and len(image) <= capacity):
        raise ValueError(f"{name}: invalid vectors or partition overflow")
    print(f"{name}: {len(image)}/{capacity} bytes, MSP={sp:#010x}, Reset={reset:#010x}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("-j", type=int, default=min(os.cpu_count() or 2, 8))
    args = parser.parse_args()
    os.chdir(ROOT)
    if not shutil.which(PREFIX + "gcc"):
        sys.exit("Add arm-none-eabi-gcc to PATH first.")
    if args.target != "TickBand_Boot":
        prepare(check=True)
    try:
        for image in ([args.target] if args.target else TARGETS):
            build(image, args.j)
    except subprocess.CalledProcessError as error:
        sys.exit(f"Tool failed: {error.cmd[0]}")
