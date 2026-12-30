"""Check the V2.4 design archive and regenerate the two searchable PCB tables."""
import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1] / "hardware"
PROJECT = ROOT / "eda/OV-Watch_V2.4_LCProject_2024-05-25.epro"
# Pin 1..9, from the two board connectors (names change across the interface).
CONNECTORS = {
    "Core": ("H5", ["GND", "SENSOR_INT", "SENSOR_SDA", "SENSOR_SCL", "LED_EN",
                    "BLE_EN", "USART1_TX", "USART1_RX", "3V3"]),
    "Back": ("H2", ["GND", "MPU6050_INT", "AHT_SDA", "AHT_SCL", "LED_EN",
                    "BLE_EN", "BLE_RX", "BLE_TX", "3V3"]),
}


def records(archive, name):
    for line in archive.read(name).decode("utf-8").splitlines():
        if line.strip():
            yield json.loads(line)


def schematic_labels(archive, project, board):
    sheet_id = board["schematic"]
    labels = {}
    for sheet in project["schematics"][sheet_id]["sheets"]:
        parts = defaultdict(dict)
        for row in records(archive, f"SHEET/{sheet_id}/{sheet['id']}.esch"):
            if row[0] == "ATTR":
                parts[row[2]][row[3]] = row[4]
        for part in parts.values():
            if not part.get("Designator") or part["Designator"].endswith("?"):
                continue
            ref = part["Designator"]
            device = project["devices"][part["Device"]]
            attrs = device["attributes"] | part
            label = attrs.get("Name", "")
            variable = re.fullmatch(r"=\{(.+?)\}", label)
            if variable:
                label = attrs.get(variable[1])
            if ref in labels:
                raise ValueError(f"Duplicate schematic designator {ref}")
            labels[ref] = (sheet["id"], label or device["title"])
    return labels


def export_board(archive, project, board, parts, nets):
    name = project["pcbs"][board["pcb"]]
    labels = schematic_labels(archive, project, board)
    pcb = list(records(archive, f"PCB/{board['pcb']}.epcb"))
    attrs = defaultdict(dict)
    for row in pcb:
        if row[0] == "ATTR":
            attrs[row[3]][row[7]] = row[8]
    refs = {}
    for row in pcb:
        if row[0] != "COMPONENT":
            continue
        fields = attrs[row[1]]
        ref = fields["Designator"]
        refs[row[1]] = ref
        sheet, label = labels[ref]
        device = project["devices"][fields["Device"]]
        footprint = fields.get("Footprint") or device["attributes"]["Footprint"]
        package = project["footprints"][footprint]["title"]
        parts.append((name, ref, sheet, label, package))
    if len(set(refs.values())) != len(refs):
        raise ValueError(f"{name}: duplicate PCB designator")
    pins = {}
    for row in pcb:
        if row[0] != "PAD_NET" or not row[3]:
            continue
        ref, pad, net = refs[row[1]], row[2], row[3]
        # One logical pin may be implemented by multiple physical pads.
        if pins.setdefault((ref, pad), net) != net:
            raise ValueError(f"{name} {ref}.{pad}: conflicting net names")
    connector, expected = CONNECTORS[name]
    for number, net in enumerate(expected, start=1):
        if pins.get((connector, str(number))) != net:
            raise ValueError(f"{name} {connector}.{number}: expected {net}")
    nets.extend((name, ref, pad, net) for (ref, pad), net in pins.items())
    print(f"{name}: {len(refs)} PCB references, {len(pins)} named pin connections, {connector} OK")


def table(filename, header, rows, write):
    def sort_key(row):
        return re.sub(r"\d+", lambda m: m[0].zfill(6), "/".join(map(str, row)))
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    for row in sorted(rows, key=sort_key):
        if any(str(field).lstrip().startswith(("=", "+", "-", "@")) for field in row):
            raise ValueError(f"Unexpected formula-like value in {row}")
        writer.writerow(row)
    content = stream.getvalue().encode("utf-8-sig")
    dest = ROOT / filename
    if write:
        dest.write_bytes(content)
    elif dest.read_bytes() != content:
        raise ValueError(f"Outdated {filename}. Review the board changes before using --write.")


def check_files():
    required_files = {PROJECT.relative_to(ROOT).as_posix()}
    for board in CONNECTORS:
        required_files.add(f"drawings/TickBand-{board}-2026.pdf")
        required_files.add(f"gerber/Gerber_{board}_2024-05-26.zip")
    entries = (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    if {line.split("  ", 1)[1] for line in entries} != required_files or len(entries) != len(required_files):
        raise ValueError("Hardware manifest must list each schematic, Gerber archive and EDA project once")
    for line in entries:
        digest, path = line.split("  ", 1)
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {path}")
    for name in CONNECTORS:
        with ZipFile(ROOT / f"gerber/Gerber_{name}_2024-05-26.zip") as gerber:
            required = {"Gerber_TopLayer.GTL", "Gerber_BottomLayer.GBL",
                        "Gerber_BoardOutlineLayer.GKO", "Drill_PTH_Through.DRL"}
            if gerber.testzip() or not required.issubset(gerber.namelist()):
                raise ValueError(f"Check {name} fabrication files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace both derived CSV files")
    args = parser.parse_args()
    check_files()
    parts, nets = [], []
    with ZipFile(PROJECT) as archive:
        project = json.loads(archive.read("project.json"))
        for name in CONNECTORS:
            export_board(archive, project, project["boards"]["Board_" + name], parts, nets)
    table("components.csv", ["板卡", "位号", "原理图页", "图纸标注或器件名", "PCB 封装"], parts, args.write)
    table("nets.csv", ["板卡", "位号", "引脚", "网络名"], nets, args.write)
