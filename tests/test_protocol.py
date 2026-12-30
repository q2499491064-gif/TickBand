"""Compile and test the firmware's actual C parser on a PC, without the STM32 SDK."""
import ctypes as ct
from datetime import date
from pathlib import Path
import os
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
FUNC = ROOT / "firmware/TickBand/User/Func"
OUT = ROOT / "build/host"
INVALID, PING, VERSION, SEND, STATUS, SET_TIME = range(6)


class DateTime(ct.Structure):
    _fields_ = [(k, ct.c_uint8) for k in ("year", "month", "day", "hour", "minute", "second")]


def setUpModule():
    global parse
    OUT.mkdir(parents=True, exist_ok=True)
    src = FUNC / "Src/tb_protocol.c"
    includes = FUNC / "Inc"
    if os.name == "nt" and shutil.which("cl"):
        lib = OUT / "protocol.dll"
        command = ["cl", "/nologo", "/std:c11", "/W4", "/WX", "/LD", f"/I{includes}",
                   src, "/link", "/EXPORT:tb_parse", f"/OUT:{lib}"]
    else:
        lib = OUT / ("protocol.dll" if os.name == "nt" else "protocol.so")
        command = [os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra", "-Werror",
                   "-shared", "-fPIC", "-I", includes, src, "-o", lib]
    subprocess.run(command, check=True, cwd=OUT)
    parse = ct.CDLL(str(lib)).tb_parse
    parse.argtypes = [ct.c_char_p, ct.c_size_t, ct.POINTER(DateTime)]
    parse.restype = ct.c_int


class Protocol(unittest.TestCase):
    def test_prefixes_and_endings(self):
        commands = {b"": PING, b"+VERSION": VERSION, b"+SEND": SEND, b"+STATUS": STATUS}
        for prefix in (b"TB", b"OV"):
            for suffix, expected in commands.items():
                for end in (b"", b"\r", b"\n", b"\r\n"):
                    frame = prefix + suffix + end
                    self.assertEqual(parse(frame, len(frame), None), expected, frame)

    def test_non_terminated_dma_data(self):
        raw = ct.create_string_buffer(b"TB+SEND", 7)
        self.assertEqual(parse(raw, 7, None), SEND)
        self.assertEqual(parse(b"TB+SENDold bytes", 7, None), SEND)
        self.assertEqual(parse(b"TB+SENDold bytes", 16, None), INVALID)
        self.assertEqual(parse(None, 7, None), INVALID)

    def test_malformed_frames_preserve_output(self):
        dt = DateTime(1, 2, 3, 4, 5, 6)
        original = bytes(dt)
        for frame in (b"", b"\n", b"\r\n", b"tb", b"TB\0", b"TB\r\r", b"TB\nTB",
                      b"TB+ST20250101000000", b"TB+ST=19991231235959", b"TB+ST=21000101000000",
                      b"TB+ST=2024010100000x", b"TB+ST=20240101240000", b"TB+ST=20240101006000",
                      b"TB+ST=20240101000060", b"TB+ST=20240101000000\r\nx", b"x"*20, b"x"*64):
            self.assertEqual(parse(frame, len(frame), ct.byref(dt)), INVALID, frame)
            self.assertEqual(bytes(dt), original)

    def test_sync_requires_destination(self):
        self.assertEqual(parse(b"TB+ST=20240229235959", 20, None), INVALID)

    def test_leap_year_and_clock(self):
        dt = DateTime()
        self.assertEqual(parse(b"OV+ST=20000229235959\r\n", 22, ct.byref(dt)), SET_TIME)
        self.assertEqual(bytes(dt), bytes([0, 2, 29, 23, 59, 59]))

    def test_calendar_against_python(self):
        dt = DateTime()
        accepted = 0
        for year in range(2000, 2100):
            for month in range(14):
                for day in range(33):
                    frame = f"TB+ST={year:04}{month:02}{day:02}000000".encode()
                    try:
                        date(year, month, day)
                    except ValueError:
                        expected = INVALID
                    else:
                        expected = SET_TIME
                        accepted += 1
                    self.assertEqual(parse(frame, len(frame), ct.byref(dt)), expected, frame)
                    if expected == SET_TIME:
                        self.assertEqual(bytes(dt), bytes([year - 2000, month, day, 0, 0, 0]))
        self.assertEqual(accepted, 36525)


if __name__ == "__main__":
    unittest.main(verbosity=2)
