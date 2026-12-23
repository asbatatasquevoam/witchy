"""Build standalone AcalyphaSpells.esp from spells/records.json (Python 3.9+)."""
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data/AcalyphaSpells.esp"
MASTERS = ("Skyrim.esm", "Update.esm", "Dawnguard.esm")
GRUP_ORDER = [
    "KYWD", "TXST", "MGEF", "ENCH", "SPEL", "ARMO", "BOOK", "LIGH",
    "MISC", "STAT", "WEAP", "COBJ", "PROJ", "EFSH", "EXPL", "IMAD",
    "FLST", "IPCT", "IPDS", "ARMA", "ARTO", "SNDR",
]


def field(tag, data):
    return struct.pack("<4sH", tag.encode("ascii"), len(data)) + data


def record(kind, form_id, payload, flags=0):
    return struct.pack("<4sIIIIHH", kind, len(payload), flags, form_id, 0, 44, 0) + payload


def decode_field(entry):
    if "hex" in entry:
        value = bytes.fromhex(entry["hex"])
    elif "form" in entry:
        value = struct.pack("<I", int(entry["form"], 16))
    elif "magnitude" in entry:
        value = struct.pack("<fII", float(entry["magnitude"]), int(entry["area"]), int(entry["duration"]))
    else:
        value = entry["text"].encode("utf-8") + b"\0"
    return field(entry["tag"], value)


def compile_standalone():
    records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
    by_type = {}
    for entry in records:
        by_type.setdefault(entry["type"], []).append(entry)

    # Sanity check: verify working MoveTo-based gravity scripts on Umbral Mass and Stranglehold
    for fid, expected in (("0300F08C", b"_knm_aca_magic_um_script"), ("03011835", b"_knm_aca_magic_darkforce_script")):
        eff, = [r for r in records if r["id"] == fid]
        vmad, = [bytes.fromhex(f["hex"]) for f in eff["fields"] if f["tag"] == "VMAD"]
        if expected not in vmad:
            raise ValueError(f"Missing {expected!r} on {fid}")

    groups = bytearray()
    total = 0
    next_id = 0x800
    for rtype in GRUP_ORDER:
        if rtype not in by_type:
            continue
        gbody = bytearray()
        for entry in by_type[rtype]:
            fid = int(entry["id"], 16)
            next_id = max(next_id, (fid & 0x00FFFFFF) + 1)
            payload = b"".join(map(decode_field, entry["fields"]))
            gbody += record(rtype.encode("ascii"), fid, payload, int(entry.get("flags", 0)))
            total += 1
        groups += struct.pack("<4sI4sIII", b"GRUP", 24 + len(gbody), rtype.encode("ascii"), 0, 0, 0) + gbody
        total += 1

    masters = b"".join(
        field("MAST", name.encode("ascii") + b"\0") + field("DATA", bytes(8))
        for name in MASTERS
    )
    header = field("HEDR", struct.pack("<fII", 1.7, total, next_id))
    header += field("CNAM", b"Witchy\0")
    header += field("SNAM", b"Acalypha Spells & Staff v0.4.5-husband | Standalone Prismatic Beam, Stranglehold, Umbral Mass (animated singularity + fade-out dissipation) & Skull of the Ominous King.\0")
    header += masters
    return record(b"TES4", 0, header) + bytes(groups)


if __name__ == "__main__":
    OUTPUT.write_bytes(compile_standalone())
    print(f"[OK] Built standalone {OUTPUT.name} ({OUTPUT.stat().st_size} B)")
