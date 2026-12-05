#!/usr/bin/env python3
"""Read Godot 4 .pck packs (v1/v2 header table, v3 directory-at-end)."""

import hashlib
import os
import struct
import sys

MAGIC = b"GDPC"


def _read_entry_ending_at(f, e):
    """v3 packs store the file table at EOF with no count: solve each record backwards."""
    for length in range(4, 4100, 4):
        pos = e - 40 - length
        if pos < 0:
            return None
        f.seek(pos)
        stored, = struct.unpack("<I", f.read(4))
        if stored != length:
            continue
        f.seek(pos + 4)
        blob = f.read(length)
        body = blob.rstrip(b"\0")
        if not body or b"\0" in body:
            continue
        if length != len(body) + ((4 - len(body) % 4) % 4):
            continue
        try:
            name = body.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if not name or any(ord(c) < 32 for c in name):
            continue
        f.seek(e - 36)
        off, size = struct.unpack("<QQ", f.read(16))
        f.read(16)                      # md5
        flags, = struct.unpack("<I", f.read(4))
        return name, off, size, flags, pos
    return None


def read_pck(path):
    size = os.path.getsize(path)
    f = open(path, "rb")
    if f.read(4) != MAGIC:
        raise ValueError(f"{path}: not a Godot .pck")
    pack_version, = struct.unpack("<I", f.read(4))
    godot = struct.unpack("<III", f.read(12))
    flags, = struct.unpack("<I", f.read(4))
    file_base, = struct.unpack("<Q", f.read(8))
    header = dict(pack_version=pack_version, godot=godot, flags=flags, file_base=file_base,
                  relative_offsets=bool(flags & 2))
    entries = []
    if pack_version >= 3:
        pos = size
        while pos > 200:
            got = _read_entry_ending_at(f, pos)
            if got is None:
                break
            name, off, fsize, fflags, pos = got
            entries.append(dict(path=name, offset=off + (file_base if flags & 2 else 0),
                                size=fsize, flags=fflags))
        entries.reverse()
    else:
        f.seek(96)
        count, = struct.unpack("<I", f.read(4))
        for _ in range(count):
            length, = struct.unpack("<I", f.read(4))
            name = f.read(length).rstrip(b"\0").decode("utf-8")
            off, fsize = struct.unpack("<QQ", f.read(16))
            f.read(16)
            fflags, = struct.unpack("<I", f.read(4))
            entries.append(dict(path=name, offset=off, size=fsize, flags=fflags))
    return header, entries, f


def extract(path, dest, needle=None, verify_md5=False):
    _, entries, f = read_pck(path)
    written = 0
    for e in entries:
        if needle and needle not in e["path"]:
            continue
        target = os.path.join(dest, e["path"])
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        f.seek(e["offset"])
        data = f.read(e["size"])
        with open(target, "wb") as out:
            out.write(data)
        written += 1
    return written


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        h, entries, _ = read_pck(sys.argv[2])
        needle = sys.argv[3] if len(sys.argv) > 3 else None
        print(f"pck v{h['pack_version']} godot={h['godot']} files={len(entries)}")
        for e in entries:
            if not needle or needle in e["path"]:
                print(f"{e['size']:>10}  {e['path']}")
    elif cmd == "extract":
        needle = sys.argv[4] if len(sys.argv) > 4 else None
        print("extracted", extract(sys.argv[2], sys.argv[3], needle))
    else:
        print(__doc__)
