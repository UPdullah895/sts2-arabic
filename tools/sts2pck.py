#!/usr/bin/env python3
"""sts2pck - read/write Godot 4 .pck resource packs (as used by Slay the Spire 2).

Why this exists: a mod's localization only loads when it sits *inside* the mod's
own .pck  ->  res://<mod_id>/localization/<lang>/<file>.json
(ModManager.GetModdedLocTables).  Plain folders next to the DLL are not scanned.

Usage
  python3 sts2pck.py list   <pack.pck> [substring]
  python3 sts2pck.py extract <pack.pck> <dest_dir> [substring]
  python3 sts2pck.py pack   <pack.pck> <src_dir>
"""
import hashlib
import json
import os
import struct
import sys

MAGIC = b"GDPC"
# PackVersion: 1,2 = directory at start, 3 = directory offset stored in header
DEFAULT_VERSION = (4, 5, 1)


# --------------------------------------------------------------------------- read
def read_pck(path):
    """Return (header, [(path, offset, size, flags, md5)]) with absolute offsets."""
    size = os.path.getsize(path)
    f = open(path, "rb")
    if f.read(4) != MAGIC:
        raise ValueError(f"{path}: not a Godot .pck")
    pack_version, = struct.unpack("<I", f.read(4))
    ver = struct.unpack("<III", f.read(12))
    flags, = struct.unpack("<I", f.read(4))
    file_base, = struct.unpack("<Q", f.read(8))
    header = dict(pack_version=pack_version, godot=ver, flags=flags, file_base=file_base)
    entries = []
    if pack_version >= 3:
        # v3: 16 reserved uint32, then dir_offset (uint64); directory may sit at EOF
        f.read(64)
        dir_offset, = struct.unpack("<Q", f.read(8))
        if dir_offset == 0:                      # directory written at end of file
            dir_offset = size
        pos = dir_offset
        while pos < size:
            f.seek(pos)
            path_len, = struct.unpack("<I", f.read(4))
            blob = f.read(path_len)
            name = blob.rstrip(b"\0").decode("utf-8")
            off, fsize = struct.unpack("<QQ", f.read(16))
            md5 = f.read(16)
            fflags, = struct.unpack("<I", f.read(4))
            entries.append((name, off + (file_base if flags & 2 else 0), fsize, fflags, md5))
            pos = f.tell()
    else:
        f.read(64)                               # reserved
        count, = struct.unpack("<I", f.read(4))
        for _ in range(count):
            path_len, = struct.unpack("<I", f.read(4))
            name = f.read(path_len).rstrip(b"\0").decode("utf-8")
            off, fsize = struct.unpack("<QQ", f.read(16))
            md5 = f.read(16)
            fflags, = struct.unpack("<I", f.read(4))
            entries.append((name, off, fsize, fflags, md5))
    return header, entries, f


def extract(path, dest, needle=None):
    _, entries, f = read_pck(path)
    n = 0
    for name, off, size, flags, md5 in entries:
        if needle and needle not in name:
            continue
        target = os.path.join(dest, name.replace("res://", ""))
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        f.seek(off)
        data = f.read(size)
        if md5 != b"\0" * 16 and hashlib.md5(data).digest() != md5:
            print(f"WARN md5 mismatch: {name}", file=sys.stderr)
        with open(target, "wb") as out:
            out.write(data)
        n += 1
    return n


# -------------------------------------------------------------------------- write
def _padded(name):
    raw = name.encode("utf-8")
    pad = (4 - len(raw) % 4) % 4
    return raw + b"\0" * pad


def write_pck(path, files, godot=DEFAULT_VERSION):
    """files: list of (res_path, bytes). Writes a v2 pack (directory at start)."""
    entries = []
    for name, data in files:
        entries.append((_padded(name), len(data), hashlib.md5(data).digest(), data))
    header_len = 4 + 4 + 12 + 4 + 8 + 64 + 4 + sum(4 + len(p) + 36 for p, _, _, _ in entries)
    offset = header_len
    table = []
    for p, n, _md5, d in entries:
        table.append((p, offset, n, d))
        offset += n + ((16 - n % 16) % 16)      # keep payloads 16-byte aligned
    out = bytearray()
    out += MAGIC
    out += struct.pack("<I", 2)                                  # pack_version
    out += struct.pack("<III", *godot)
    out += struct.pack("<I", 0)                                  # pack_flags
    # Godot adds file_base to every entry offset, so keep it 0 and store absolute offsets.
    out += struct.pack("<Q", 0)                                  # file_base
    out += b"\0" * 64                                            # reserved
    out += struct.pack("<I", len(table))
    for p, off, n, d in table:
        out += struct.pack("<I", len(p))
        out += p
        out += struct.pack("<QQ", off, n)
        out += hashlib.md5(d).digest()
        out += struct.pack("<I", 0)
    assert len(out) == header_len, (len(out), header_len)
    for p, off, n, d in table:
        out += d
        out += b"\0" * ((16 - n % 16) % 16)
    with open(path, "wb") as fh:
        fh.write(out)
    return len(table), len(out)


def _collect(src):
    files = []
    for root, _, names in os.walk(src):
        for n in sorted(names):
            full = os.path.join(root, n)
            rel = os.path.relpath(full, src).replace(os.sep, "/")
            files.append((rel, open(full, "rb").read()))
    return files


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "list":
        h, entries, _ = read_pck(sys.argv[2])
        needle = sys.argv[3] if len(sys.argv) > 3 else None
        print(f"pck v{h['pack_version']} godot {h['godot']} files={len(entries)}")
        for name, off, size, flags, _ in entries:
            if not needle or needle in name:
                print(f"{size:>10}  {name}")
    elif cmd == "extract":
        needle = sys.argv[4] if len(sys.argv) > 4 else None
        print("extracted", extract(sys.argv[2], sys.argv[3], needle))
    elif cmd == "pack":
        n, total = write_pck(sys.argv[2], _collect(sys.argv[3]))
        print(f"wrote {sys.argv[2]}: {n} files, {total} bytes")
    else:
        print(__doc__)
        raise SystemExit(2)
